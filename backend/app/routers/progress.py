from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.deps import require_roles
from app.services import progress_service

router = APIRouter(tags=["progress"])


def _get_course(db: Session, course_id: int) -> models.Course:
    course = db.get(models.Course, course_id)
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")
    return course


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
