from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app import services
from app.database import get_db
from app.deps import current_user
from app.models import User
from app.schemas import DecisionIn, DecisionUpdateIn, FinalizeIn

router = APIRouter(prefix="/api/decisions", tags=["decisions"])


@router.get("")
def list_decisions(status: str | None = None, q: str | None = None,
                   user: User = Depends(current_user), db: Session = Depends(get_db)):
    return services.list_decisions(db, user.id, status, q)


@router.post("", status_code=201)
def create(body: DecisionIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return services.create_decision(db, user.id, body.title, body.description)


@router.get("/{decision_id}")
def get(decision_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return services.get_decision(db, user.id, decision_id)


@router.patch("/{decision_id}")
def update(decision_id: int, body: DecisionUpdateIn,
           user: User = Depends(current_user), db: Session = Depends(get_db)):
    return services.update_decision(db, user.id, decision_id, body.title, body.description)


@router.delete("/{decision_id}", status_code=204)
def delete(decision_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    services.delete_decision(db, user.id, decision_id)
    return Response(status_code=204)


@router.post("/{decision_id}/finalize")
def finalize(decision_id: int, body: FinalizeIn,
             user: User = Depends(current_user), db: Session = Depends(get_db)):
    return services.finalize(db, user.id, decision_id, body.option_id, body.rationale)
