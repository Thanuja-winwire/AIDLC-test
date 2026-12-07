"""Lesson endpoints: manage (instructor) and learn (ordered list, detail, download)."""
import os
from typing import List

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..deps import ensure_course_access, get_current_user
from ..models import Attachment, Course, Lesson, LessonCompletion, User
from ..schemas import AttachmentOut, LessonCreate, LessonDetail, LessonOut
from ..services import storage_service

router = APIRouter(tags=["lessons"])


def _get_course(db: Session, course_id: int) -> Course:
    course = db.get(Course, course_id)
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")
    return course


def _ensure_manager(user: User, course: Course) -> None:
    if user.role == "admin":
        return
    if user.role == "instructor" and course.instructor_id == user.id:
        return
    raise HTTPException(status_code=403, detail="Forbidden")


def _ordered(db: Session, course_id: int) -> List[Lesson]:
    return (
        db.query(Lesson)
        .filter(Lesson.course_id == course_id)
        .order_by(Lesson.position, Lesson.id)
        .all()
    )


def _renumber(lessons: List[Lesson]) -> None:
    for index, lesson in enumerate(lessons, start=1):
        lesson.position = index


@router.get("/courses/{course_id}/lessons", response_model=List[LessonOut])
def list_lessons(
    course_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    course = _get_course(db, course_id)
    ensure_course_access(db, user, course)
    return _ordered(db, course_id)


@router.post("/courses/{course_id}/lessons", response_model=LessonOut, status_code=201)
def create_lesson(
    course_id: int,
    body: LessonCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    course = _get_course(db, course_id)
    _ensure_manager(user, course)
    lessons = _ordered(db, course_id)
    lesson = Lesson(
        course_id=course_id,
        title=body.title,
        content=body.content,
        video_url=body.video_url,
        position=len(lessons) + 1,
    )
    db.add(lesson)
    db.flush()
    if body.position is not None:
        target = min(body.position, len(lessons) + 1)
        lessons.insert(target - 1, lesson)
        _renumber(lessons)
    db.commit()
    db.refresh(lesson)
    return lesson


@router.get("/lessons/{lesson_id}", response_model=LessonDetail)
def get_lesson(
    lesson_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    lesson = db.get(Lesson, lesson_id)
    if lesson is None:
        raise HTTPException(status_code=404, detail="Lesson not found")
    ensure_course_access(db, user, _get_course(db, lesson.course_id))
    attachments = (
        db.query(Attachment).filter(Attachment.lesson_id == lesson_id).order_by(Attachment.id).all()
    )
    completed = (
        db.query(LessonCompletion)
        .filter(LessonCompletion.student_id == user.id, LessonCompletion.lesson_id == lesson_id)
        .first()
        is not None
    )
    return LessonDetail(
        id=lesson.id,
        course_id=lesson.course_id,
        title=lesson.title,
        content=lesson.content,
        video_url=lesson.video_url,
        position=lesson.position,
        attachments=[AttachmentOut.model_validate(a) for a in attachments],
        completed=completed,
    )


@router.put("/lessons/{lesson_id}", response_model=LessonOut)
def update_lesson(
    lesson_id: int,
    body: LessonCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    lesson = db.get(Lesson, lesson_id)
    if lesson is None:
        raise HTTPException(status_code=404, detail="Lesson not found")
    _ensure_manager(user, _get_course(db, lesson.course_id))
    lesson.title = body.title
    lesson.content = body.content
    lesson.video_url = body.video_url
    if body.position is not None:
        lessons = [le for le in _ordered(db, lesson.course_id) if le.id != lesson.id]
        target = min(body.position, len(lessons) + 1)
        lessons.insert(target - 1, lesson)
        _renumber(lessons)
    db.commit()
    db.refresh(lesson)
    return lesson


@router.delete("/lessons/{lesson_id}", status_code=204)
def delete_lesson(
    lesson_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    lesson = db.get(Lesson, lesson_id)
    if lesson is None:
        raise HTTPException(status_code=404, detail="Lesson not found")
    course_id = lesson.course_id
    _ensure_manager(user, _get_course(db, course_id))
    for att in db.query(Attachment).filter(Attachment.lesson_id == lesson_id).all():
        storage_service.delete_stored(att.stored_path)
        db.delete(att)
    db.query(LessonCompletion).filter(LessonCompletion.lesson_id == lesson_id).delete()
    db.delete(lesson)
    db.flush()
    _renumber(_ordered(db, course_id))
    db.commit()
    return Response(status_code=204)


@router.post("/lessons/{lesson_id}/attachments", response_model=AttachmentOut, status_code=201)
async def upload_attachment(
    lesson_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    lesson = db.get(Lesson, lesson_id)
    if lesson is None:
        raise HTTPException(status_code=404, detail="Lesson not found")
    _ensure_manager(user, _get_course(db, lesson.course_id))
    meta = await storage_service.save_upload(file)
    attachment = Attachment(lesson_id=lesson_id, **meta)
    db.add(attachment)
    db.commit()
    db.refresh(attachment)
    return attachment


@router.delete("/attachments/{attachment_id}", status_code=204)
def delete_attachment(
    attachment_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    attachment = db.get(Attachment, attachment_id)
    if attachment is None:
        raise HTTPException(status_code=404, detail="Attachment not found")
    lesson = db.get(Lesson, attachment.lesson_id)
    _ensure_manager(user, _get_course(db, lesson.course_id))
    storage_service.delete_stored(attachment.stored_path)
    db.delete(attachment)
    db.commit()
    return Response(status_code=204)


def _resolve_stored_path(stored_path: str) -> str:
    """Resolve a stored path: absolute, relative to the working dir (as saved
    by the storage service), or relative to STORAGE_DIR. Must stay inside STORAGE_DIR."""
    base = os.path.realpath(settings.STORAGE_DIR)
    if os.path.isabs(stored_path):
        candidates = [os.path.realpath(stored_path)]
    else:
        candidates = [
            os.path.realpath(stored_path),
            os.path.realpath(os.path.join(base, stored_path)),
        ]
    for full in candidates:
        try:
            inside = os.path.commonpath([base, full]) == base
        except ValueError:
            inside = False
        if inside and os.path.isfile(full):
            return full
    raise HTTPException(status_code=404, detail="File not found")


@router.get("/attachments/{attachment_id}/download")
def download_attachment(
    attachment_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    attachment = db.get(Attachment, attachment_id)
    if attachment is None:
        raise HTTPException(status_code=404, detail="Attachment not found")
    lesson = db.get(Lesson, attachment.lesson_id)
    ensure_course_access(db, user, _get_course(db, lesson.course_id))
    path = _resolve_stored_path(attachment.stored_path)
    return FileResponse(
        path,
        media_type=attachment.content_type or "application/octet-stream",
        filename=attachment.filename,
    )
