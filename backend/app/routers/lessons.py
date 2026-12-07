"""Lesson endpoints: ordered reads, instructor management, attachments and download."""
import os
from typing import List

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from .. import models, schemas
from ..config import settings
from ..database import get_db
from ..deps import ensure_course_access, get_current_user, require_roles
from ..services import storage_service

router = APIRouter(tags=["lessons"])


def _get_course(db: Session, course_id: int) -> models.Course:
    course = db.get(models.Course, course_id)
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")
    return course


def _manageable_course(db: Session, course_id: int, user: models.User) -> models.Course:
    course = _get_course(db, course_id)
    if user.role != "admin" and course.instructor_id != user.id:
        raise HTTPException(status_code=403, detail="Only the course's instructor can manage lessons")
    return course


def _get_lesson(db: Session, lesson_id: int) -> models.Lesson:
    lesson = db.get(models.Lesson, lesson_id)
    if lesson is None:
        raise HTTPException(status_code=404, detail="Lesson not found")
    return lesson


def _ordered(db: Session, course_id: int) -> List[models.Lesson]:
    return (
        db.query(models.Lesson)
        .filter(models.Lesson.course_id == course_id)
        .order_by(models.Lesson.position, models.Lesson.id)
        .all()
    )


def _renumber(lessons: List[models.Lesson]) -> None:
    for index, lesson in enumerate(lessons, start=1):
        lesson.position = index


def _clean_video(url):
    url = (url or "").strip()
    if not url:
        return None
    if not url.lower().startswith(("http://", "https://")):
        raise HTTPException(status_code=422, detail="Video link must start with http:// or https://")
    return url


@router.get("/courses/{course_id}/lessons", response_model=List[schemas.LessonOut])
def list_lessons(
    course_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    course = _get_course(db, course_id)
    ensure_course_access(db, user, course)
    return _ordered(db, course_id)


@router.post("/courses/{course_id}/lessons", response_model=schemas.LessonOut, status_code=201)
def create_lesson(
    course_id: int,
    body: schemas.LessonCreate,
    db: Session = Depends(get_db),
    user: models.User = Depends(require_roles("instructor", "admin")),
):
    _manageable_course(db, course_id, user)
    lessons = _ordered(db, course_id)
    lesson = models.Lesson(
        course_id=course_id,
        title=body.title.strip(),
        content=body.content,
        video_url=_clean_video(body.video_url),
        position=len(lessons) + 1,
    )
    db.add(lesson)
    db.flush()
    if body.position is not None and body.position <= len(lessons):
        lessons.insert(body.position - 1, lesson)
        _renumber(lessons)
    db.commit()
    db.refresh(lesson)
    return lesson


@router.get("/lessons/{lesson_id}", response_model=schemas.LessonDetail)
def get_lesson(
    lesson_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    lesson = _get_lesson(db, lesson_id)
    ensure_course_access(db, user, _get_course(db, lesson.course_id))
    attachments = (
        db.query(models.Attachment)
        .filter(models.Attachment.lesson_id == lesson_id)
        .order_by(models.Attachment.id)
        .all()
    )
    completed = (
        db.query(models.LessonCompletion)
        .filter(
            models.LessonCompletion.student_id == user.id,
            models.LessonCompletion.lesson_id == lesson_id,
        )
        .first()
        is not None
    )
    return schemas.LessonDetail(
        id=lesson.id,
        course_id=lesson.course_id,
        title=lesson.title,
        content=lesson.content,
        video_url=lesson.video_url,
        position=lesson.position,
        attachments=[schemas.AttachmentOut.model_validate(a) for a in attachments],
        completed=completed,
    )


@router.put("/lessons/{lesson_id}", response_model=schemas.LessonOut)
def update_lesson(
    lesson_id: int,
    body: schemas.LessonUpdate,
    db: Session = Depends(get_db),
    user: models.User = Depends(require_roles("instructor", "admin")),
):
    lesson = _get_lesson(db, lesson_id)
    _manageable_course(db, lesson.course_id, user)
    lesson.title = body.title.strip()
    lesson.content = body.content
    lesson.video_url = _clean_video(body.video_url)
    if body.position is not None:
        lessons = [item for item in _ordered(db, lesson.course_id) if item.id != lesson.id]
        lessons.insert(min(body.position, len(lessons) + 1) - 1, lesson)
        _renumber(lessons)
    db.commit()
    db.refresh(lesson)
    return lesson


@router.delete("/lessons/{lesson_id}", status_code=204)
def delete_lesson(
    lesson_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(require_roles("instructor", "admin")),
):
    lesson = _get_lesson(db, lesson_id)
    _manageable_course(db, lesson.course_id, user)
    course_id = lesson.course_id
    paths = [a.stored_path for a in lesson.attachments]
    db.delete(lesson)
    db.flush()
    _renumber(_ordered(db, course_id))
    db.commit()
    for path in paths:
        storage_service.delete_stored(path)


@router.post("/lessons/{lesson_id}/attachments", response_model=schemas.AttachmentOut, status_code=201)
async def upload_attachment(
    lesson_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: models.User = Depends(require_roles("instructor", "admin")),
):
    lesson = _get_lesson(db, lesson_id)
    _manageable_course(db, lesson.course_id, user)
    meta = await storage_service.save_upload(file)
    attachment = models.Attachment(lesson_id=lesson.id, **meta)
    db.add(attachment)
    db.commit()
    db.refresh(attachment)
    return attachment


def _resolve_stored_path(stored_path: str) -> str:
    if os.path.isabs(stored_path):
        return stored_path
    base = os.path.realpath(settings.STORAGE_DIR)
    full = os.path.realpath(os.path.join(base, stored_path))
    if os.path.commonpath([base, full]) != base:
        raise HTTPException(status_code=404, detail="File not found")
    return full


@router.get("/attachments/{attachment_id}/download")
def download_attachment(
    attachment_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    attachment = db.get(models.Attachment, attachment_id)
    if attachment is None:
        raise HTTPException(status_code=404, detail="Attachment not found")
    lesson = db.get(models.Lesson, attachment.lesson_id)
    ensure_course_access(db, user, _get_course(db, lesson.course_id))
    path = _resolve_stored_path(attachment.stored_path)
    if not os.path.isfile(path):
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(
        path,
        media_type=attachment.content_type or "application/octet-stream",
        filename=attachment.filename,
    )


@router.delete("/attachments/{attachment_id}", status_code=204)
def delete_attachment(
    attachment_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(require_roles("instructor", "admin")),
):
    attachment = db.get(models.Attachment, attachment_id)
    if attachment is None:
        raise HTTPException(status_code=404, detail="Attachment not found")
    _manageable_course(db, attachment.lesson.course_id, user)
    path = attachment.stored_path
    db.delete(attachment)
    db.commit()
    storage_service.delete_stored(path)
