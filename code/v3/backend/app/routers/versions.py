from typing import Optional

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app import version_service
from app.database import get_db
from app.deps import current_user
from app.models import User
from app.schemas import RestoreIn

router = APIRouter(prefix="/api/decisions", tags=["versions"])


@router.get("/{decision_id}/versions")
def list_versions(
    decision_id: int,
    response: Response,
    limit: Optional[int] = Query(None, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    rows, total = version_service.list_versions_page(db, user.id, decision_id, limit, offset)
    response.headers["X-Total-Count"] = str(total)
    return rows


@router.get("/{decision_id}/versions/{number}")
def get_version(decision_id: int, number: int,
                user: User = Depends(current_user), db: Session = Depends(get_db)):
    return version_service.get_version(db, user.id, decision_id, number)


@router.post("/{decision_id}/versions/{number}/restore")
def restore(decision_id: int, number: int, body: Optional[RestoreIn] = None,
            user: User = Depends(current_user), db: Session = Depends(get_db)):
    expected = body.expected_version if body else None
    return version_service.restore(db, user.id, decision_id, number, expected)
