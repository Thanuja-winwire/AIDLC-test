from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, or_
from sqlalchemy.orm import Session, joinedload

from ..database import get_db
from ..models import Course
from ..schemas import CourseOut

router = APIRouter(tags=["courses"])


@router.get("/courses", response_model=List[CourseOut])
def list_courses(
    q: Optional[str] = Query(None, description="Keyword matched against title and description"),
    category: Optional[str] = Query(None, description="Exact category (case-insensitive)"),
    db: Session = Depends(get_db),
):
    """Public catalog: published courses only, optionally filtered."""
    query = (
        db.query(Course)
        .options(joinedload(Course.instructor))
        .filter(Course.status == "published")
    )
    if q and q.strip():
        like = f"%{q.strip().lower()}%"
        query = query.filter(
            or_(func.lower(Course.title).like(like), func.lower(Course.description).like(like))
        )
    if category and category.strip():
        query = query.filter(func.lower(Course.category) == category.strip().lower())

    courses = query.order_by(Course.created_at.desc(), Course.id.desc()).all()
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
