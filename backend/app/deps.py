"""Shared FastAPI dependencies: current user, role checks, course access."""
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from .database import get_db
from .models import Course, Enrollment, User
from .security import decode_token

bearer = HTTPBearer(auto_error=False)


def _subject_id(decoded):
    """Accept either a user id or a payload dict from decode_token."""
    if decoded is None or decoded == "":
        return None
    if isinstance(decoded, dict):
        decoded = decoded.get("sub")
        if decoded is None:
            return None
    try:
        return int(decoded)
    except (TypeError, ValueError):
        return None


def get_current_user(
    creds: HTTPAuthorizationCredentials = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    if creds is None:
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_id = _subject_id(decode_token(creds.credentials))
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is deactivated")
    return user


def require_roles(*roles: str):
    def checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(status_code=403, detail="Forbidden")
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
