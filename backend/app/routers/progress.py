"""Lesson completion and course progress endpoints."""
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..deps import ensure_course_access, require_roles
from ..models import Course, Lesson, User
from ..schemas import CompleteOut
from ..services import progress_service

router = APIRouter(tags=["progress"])


def _get_course(db: Session, course_id: int) -> models.Course:
    course = db.get(models.Course, course_id)
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")
    return course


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


@router.get("/courses/{course_id}/progress", response_model=schemas.ProgressOut)
def my_progress(
    course_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(require_roles("student")),
):
    _get_course(db, course_id)
    enrolled = (
        db.query(models.Enrollment.id)
        .filter(models.Enrollment.course_id == course_id, models.Enrollment.student_id == user.id)
        .first()
    )
    if enrolled is None:
        raise HTTPException(status_code=403, detail="You are not enrolled in this course")
    return progress_service.compute_progress(db, user.id, course_id)


@router.get("/courses/{course_id}/progress/students", response_model=List[schemas.StudentProgressOut])
def students_progress(
    course_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(require_roles("instructor", "admin")),
):
    course = _get_course(db, course_id)
    if user.role != "admin" and course.instructor_id != user.id:
        raise HTTPException(status_code=403, detail="Only the course's instructor can see student progress")
    return progress_service.course_student_progress(db, course_id)
