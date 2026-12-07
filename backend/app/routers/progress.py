"""Lesson completion endpoint."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import ensure_course_access, require_roles
from ..models import Course, Lesson, User
from ..schemas import CompleteOut
from ..services import progress_service

router = APIRouter(tags=["progress"])


@router.post("/lessons/{lesson_id}/complete", response_model=CompleteOut)
def complete_lesson(
    lesson_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("student")),
):
    lesson = db.get(Lesson, lesson_id)
    if lesson is None:
        raise HTTPException(status_code=404, detail="Lesson not found")
    ensure_course_access(db, user, db.get(Course, lesson.course_id))
    progress_service.mark_lesson_complete(db, user.id, lesson_id)
    progress = progress_service.course_progress(db, user.id, lesson.course_id)
    # Certificates are issued by the certificates story; none exist yet here.
    return CompleteOut(progress=progress, certificate_code=None)
