from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import services
from app.database import get_db
from app.deps import current_user
from app.models import User
from app.schemas import OutcomeIn

router = APIRouter(prefix="/api/decisions", tags=["outcomes"])


@router.put("/{decision_id}/outcome")
def save_outcome(decision_id: int, body: OutcomeIn,
                 user: User = Depends(current_user), db: Session = Depends(get_db)):
    return services.save_outcome(db, user.id, decision_id, body.note, body.rating)
