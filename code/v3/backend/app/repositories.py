from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Decision, DecisionVersion, Option, ProCon, User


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


# ---------- versions (read-only queries; versions are append-only, BR-34) ----------
def max_version_number(db: Session, decision_id: int) -> int:
    return db.scalar(
        select(func.coalesce(func.max(DecisionVersion.version_number), 0)).where(
            DecisionVersion.decision_id == decision_id
        )
    )


def count_versions(db: Session, decision_id: int) -> int:
    return db.scalar(
        select(func.count()).select_from(DecisionVersion).where(DecisionVersion.decision_id == decision_id)
    )


def list_versions(
    db: Session, decision_id: int, limit: int | None = None, offset: int = 0
) -> list[DecisionVersion]:
    """Newest first (BR-41). No limit means everything (v2 behaviour)."""
    stmt = (
        select(DecisionVersion)
        .where(DecisionVersion.decision_id == decision_id)
        .order_by(DecisionVersion.version_number.desc())
    )
    if offset:
        stmt = stmt.offset(offset)
    if limit is not None:
        stmt = stmt.limit(limit)
    return list(db.scalars(stmt))


def get_version(db: Session, decision_id: int, version_number: int) -> DecisionVersion | None:
    return db.scalar(
        select(DecisionVersion).where(
            DecisionVersion.decision_id == decision_id, DecisionVersion.version_number == version_number
        )
    )
