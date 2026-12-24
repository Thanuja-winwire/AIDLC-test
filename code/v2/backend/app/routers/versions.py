from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import version_service
from app.database import get_db
from app.deps import current_user
from app.models import User

router = APIRouter(prefix="/api/decisions", tags=["versions"])


@router.get("/{decision_id}/versions")
def list_versions(decision_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return version_service.list_versions(db, user.id, decision_id)


@router.get("/{decision_id}/versions/{number}")
def get_version(decision_id: int, number: int,
                user: User = Depends(current_user), db: Session = Depends(get_db)):
    return version_service.get_version(db, user.id, decision_id, number)


@router.post("/{decision_id}/versions/{number}/restore")
def restore(decision_id: int, number: int,
            user: User = Depends(current_user), db: Session = Depends(get_db)):
    return version_service.restore(db, user.id, decision_id, number)
