"""Admin dashboard: stats and course oversight."""
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session, joinedload

from ..database import get_db
from ..deps import require_roles
from ..models import Course, User
from ..schemas import AdminStats, CourseOut
from ..services import stats_service

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats", response_model=AdminStats)
def stats(
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin")),
):
    return stats_service.platform_stats(db)


@router.get("/courses", response_model=List[CourseOut])
def all_courses(
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin")),
):
    courses = (
        db.query(Course)
        .options(joinedload(Course.instructor))
        .order_by(Course.created_at.desc(), Course.id.desc())
        .all()
    )
    return [
        CourseOut(
            id=c.id,
            title=c.title,
            description=c.description,
            category=c.category,
            status=c.status,
            instructor_id=c.instructor_id,
            instructor_name=c.instructor.name if c.instructor else None,
            created_at=c.created_at,
        )
        for c in courses
    ]


@router.delete("/courses/{course_id}", status_code=204)
def remove_course(
    course_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin")),
):
    course = db.get(Course, course_id)
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")
    stats_service.delete_course(db, course)
    return Response(status_code=204)
