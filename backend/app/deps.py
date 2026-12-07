"""Shared FastAPI dependencies: current user, role checks, course access."""
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from . import models, security
from .database import get_db
from .models import Course, Enrollment, User

_bearer = HTTPBearer(auto_error=False)


def get_current_user(
    creds: HTTPAuthorizationCredentials = Depends(_bearer),
    db: Session = Depends(get_db),
) -> models.User:
    if creds is None:
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_id = security.decode_token(creds.credentials)
    user = db.get(models.User, user_id) if user_id else None
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return user


def require_roles(*roles: str):
    def checker(user: models.User = Depends(get_current_user)) -> models.User:
        if user.role not in roles:
            raise HTTPException(status_code=403, detail="Not allowed")
        return user

    return checker


def ensure_course_access(db: Session, user: User, course: Course) -> None:
    """Allow admins, the owning instructor and enrolled students; otherwise 403."""
    if user.role == "admin":
        return
    if user.role == "instructor" and course.instructor_id == user.id:
        return
    if user.role == "student":
        enrolled = (
            db.query(Enrollment)
            .filter(Enrollment.student_id == user.id, Enrollment.course_id == course.id)
            .first()
        )
        if enrolled:
            return
    raise HTTPException(status_code=403, detail="Not enrolled in this course")
