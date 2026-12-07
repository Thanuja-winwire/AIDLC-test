"""Learning endpoints: ordered lessons, lesson detail and attachment download."""
import os
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..deps import ensure_course_access, get_current_user
from ..models import Attachment, Course, Lesson, LessonCompletion, User
from ..schemas import AttachmentOut, LessonDetail, LessonOut

router = APIRouter(tags=["lessons"])


def _get_course(db: Session, course_id: int) -> Course:
    course = db.get(Course, course_id)
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")
    return course


@router.get("/courses/{course_id}/lessons", response_model=List[LessonOut])
def list_lessons(
    course_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    course = _get_course(db, course_id)
    ensure_course_access(db, user, course)
    return (
        db.query(Lesson)
        .filter(Lesson.course_id == course_id)
        .order_by(Lesson.position, Lesson.id)
        .all()
    )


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
