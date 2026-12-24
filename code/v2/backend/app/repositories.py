from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Decision, Option, ProCon, User


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.scalar(select(User).where(User.email == email.lower()))


def get_user(db: Session, user_id: int) -> User | None:
    return db.get(User, user_id)


def add(db: Session, obj):
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def delete(db: Session, obj) -> None:
    db.delete(obj)
    db.commit()


def list_decisions(db: Session, owner_id: int, q: str | None = None) -> list[Decision]:
    stmt = select(Decision).where(Decision.owner_id == owner_id)
    if q:
        stmt = stmt.where(Decision.title.ilike(f"%{q}%"))
    stmt = stmt.order_by(Decision.created_at.desc(), Decision.id.desc())
    return list(db.scalars(stmt))


def get_decision(db: Session, owner_id: int, decision_id: int) -> Decision | None:
    return db.scalar(select(Decision).where(Decision.id == decision_id, Decision.owner_id == owner_id))


def get_option(db: Session, owner_id: int, option_id: int) -> Option | None:
    return db.scalar(
        select(Option).join(Decision).where(Option.id == option_id, Decision.owner_id == owner_id)
    )


def get_item(db: Session, owner_id: int, item_id: int) -> ProCon | None:
    return db.scalar(
        select(ProCon)
        .join(Option, ProCon.option_id == Option.id)
        .join(Decision, Option.decision_id == Decision.id)
        .where(ProCon.id == item_id, Decision.owner_id == owner_id)
    )
