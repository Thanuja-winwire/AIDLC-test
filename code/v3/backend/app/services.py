"""Owner-scoped business logic. Every lookup is filtered by owner (BR-4).

Versioning (BR-27..BR-35): significant changes record one DecisionVersion in the
same transaction as the change, and the service commits exactly once.

v3: a race on version numbers (unique constraint) is rolled back and reported as 409.
"""
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import repositories as repo
from app import versioning
from app.models import Decision, Option, Outcome, ProCon, User, utcnow
from app.scoring import rank_scores, score_items
from app.security import create_token, hash_password, verify_password

CONFLICT_MESSAGE = "This decision was changed by another request. Reload and try again."


class ServiceError(Exception):
    def __init__(self, status: int, message: str):
        self.status = status
        self.message = message
        super().__init__(message)


def _iso(dt):
    return dt.isoformat() + "Z" if dt else None


def conflict(db: Session) -> ServiceError:
    """Roll the session back and build the 409 for a lost race."""
    db.rollback()
    return ServiceError(409, CONFLICT_MESSAGE)


# ---------- auth ----------
def register(db: Session, email: str, password: str) -> dict:
    if repo.get_user_by_email(db, email):
        raise ServiceError(409, "An account with this email already exists")  # BR-1
    user = repo.add(db, User(email=email, password_hash=hash_password(password)))
    return {"token": create_token(user.id), "user": {"id": user.id, "email": user.email}}


def login(db: Session, email: str, password: str) -> dict:
    user = repo.get_user_by_email(db, email.strip())
    if not user or not verify_password(password, user.password_hash):
        raise ServiceError(401, "Incorrect email or password")  # BR-3 generic
    return {"token": create_token(user.id), "user": {"id": user.id, "email": user.email}}


# ---------- serialization ----------
def _item(i: ProCon) -> dict:
    return {"id": i.id, "type": i.type, "text": i.text, "weight": i.weight}


def _options_view(d: Decision) -> list[dict]:
    scores = {o.id: score_items(o.items) for o in d.options}
    ranks = rank_scores(scores)
    return [
        {
            "id": o.id,
            "name": o.name,
            "notes": o.notes,
            "position": o.position,
            "score": scores[o.id],
            "rank": ranks[o.id],
            "is_final": d.final_option_id == o.id,
            "items": [_item(i) for i in o.items],
        }
        for o in d.options
    ]


def _outcome(d: Decision):
    if not d.outcome:
        return None
    return {"note": d.outcome.note, "rating": d.outcome.rating, "reviewed_at": _iso(d.outcome.reviewed_at)}


def detail(d: Decision) -> dict:
    return {
        "id": d.id,
        "title": d.title,
        "description": d.description,
        "status": d.display_status,
        "locked": d.status == "Decided",
        "final_option_id": d.final_option_id,
        "rationale": d.rationale,
        "created_at": _iso(d.created_at),
        "decided_at": _iso(d.decided_at),
        "options": _options_view(d),
        "outcome": _outcome(d),
    }


def summary(d: Decision) -> dict:
    final = next((o for o in d.options if o.id == d.final_option_id), None)
    return {
        "id": d.id,
        "title": d.title,
        "status": d.display_status,
        "option_count": len(d.options),
        "final_option_name": final.name if final else None,
        "outcome_rating": d.outcome.rating if d.outcome else None,
        "created_at": _iso(d.created_at),
        "decided_at": _iso(d.decided_at),
    }


# ---------- lookups ----------
def _decision(db, uid, decision_id) -> Decision:
    d = repo.get_decision(db, uid, decision_id)
    if not d:
        raise ServiceError(404, "Decision not found")
    return d


def _option(db, uid, option_id) -> Option:
    o = repo.get_option(db, uid, option_id)
    if not o:
        raise ServiceError(404, "Option not found")
    return o


def _item_obj(db, uid, item_id) -> ProCon:
    i = repo.get_item(db, uid, item_id)
    if not i:
        raise ServiceError(404, "Pro/con not found")
    return i


def _require_draft(d: Decision):
    if d.status != "Draft":  # BR-11, BR-12
        raise ServiceError(409, "This decision is already decided, so its options and pros/cons are locked.")


def _begin_versioned(db: Session, d: Decision) -> dict:
    """Baseline pre-versioning decisions, then return the pre-change snapshot."""
    try:
        versioning.ensure_baseline(db, d)
    except IntegrityError:
        raise conflict(db)
    return versioning.snapshot(d)


def _commit_versioned(db: Session, d: Decision, uid: int, before: dict) -> dict:
    try:
        versioning.record_if_changed(db, d, uid, before)
        db.commit()
    except IntegrityError:
        raise conflict(db)
    db.refresh(d)
    return detail(d)


# ---------- decisions ----------
def list_decisions(db, uid, status: str | None, q: str | None) -> list[dict]:
    rows = repo.list_decisions(db, uid, q.strip() if q else None)
    if status:
        rows = [d for d in rows if d.display_status.lower() == status.lower()]
    return [summary(d) for d in rows]


def create_decision(db, uid, title, description) -> dict:
    d = Decision(owner_id=uid, title=title, description=description, status="Draft")
    db.add(d)
    try:
        db.flush()
        versioning.record_version(db, d, uid, "Decision created")  # version 1
        db.commit()
    except IntegrityError:
        raise conflict(db)
    db.refresh(d)
    return detail(d)


def get_decision(db, uid, decision_id) -> dict:
    return detail(_decision(db, uid, decision_id))


def update_decision(db, uid, decision_id, title, description) -> dict:
    d = _decision(db, uid, decision_id)
    changed = (title is not None and title != d.title) or (
        description is not None and description != d.description
    )
    before = _begin_versioned(db, d) if changed else None
    if title is not None:
        d.title = title
    if description is not None:
        d.description = description
    if before is None:
        db.commit()
        return detail(d)
    return _commit_versioned(db, d, uid, before)


def delete_decision(db, uid, decision_id) -> None:
    repo.delete(db, _decision(db, uid, decision_id))  # BR-9 / BR-42 cascade incl. versions


def finalize(db, uid, decision_id, option_id, rationale) -> dict:
    d = _decision(db, uid, decision_id)
    if d.status != "Draft":
        raise ServiceError(409, "This decision has already been decided.")  # BR-22
    if len(d.options) < 2:
        raise ServiceError(409, "Add at least 2 options before saving a final decision.")  # BR-18
    if option_id not in {o.id for o in d.options}:
        raise ServiceError(422, "The chosen option does not belong to this decision.")  # BR-19
    before = _begin_versioned(db, d)
    d.status = "Decided"
    d.final_option_id = option_id
    d.rationale = rationale or ""
    d.decided_at = utcnow()
    return _commit_versioned(db, d, uid, before)


# ---------- options ----------
def add_option(db, uid, decision_id, name, notes) -> dict:
    d = _decision(db, uid, decision_id)
    _require_draft(d)
    before = _begin_versioned(db, d)
    pos = max((o.position for o in d.options), default=-1) + 1
    db.add(Option(decision_id=d.id, name=name, notes=notes, position=pos))
    return _commit_versioned(db, d, uid, before)


def update_option(db, uid, option_id, name, notes) -> dict:
    o = _option(db, uid, option_id)
    _require_draft(o.decision)
    if name is not None:
        o.name = name
    if notes is not None:
        o.notes = notes
    db.commit()  # renames/notes are not significant (BR-28)
    return detail(o.decision)


def delete_option(db, uid, option_id) -> dict:
    o = _option(db, uid, option_id)
    d = o.decision
    _require_draft(d)
    if d.final_option_id == o.id:  # BR-13
        raise ServiceError(409, "The chosen option cannot be deleted.")
    before = _begin_versioned(db, d)
    db.delete(o)
    return _commit_versioned(db, d, uid, before)


# ---------- pros / cons (never create versions, BR-28) ----------
def add_item(db, uid, option_id, type_, text, weight) -> dict:
    o = _option(db, uid, option_id)
    _require_draft(o.decision)
    repo.add(db, ProCon(option_id=o.id, type=type_, text=text, weight=weight))
    db.refresh(o.decision)
    return detail(o.decision)


def update_item(db, uid, item_id, type_, text, weight) -> dict:
    i = _item_obj(db, uid, item_id)
    d = i.option.decision
    _require_draft(d)
    if type_ is not None:
        i.type = type_
    if text is not None:
        i.text = text
    if weight is not None:
        i.weight = weight
    db.commit()
    db.refresh(d)
    return detail(d)


def delete_item(db, uid, item_id) -> dict:
    i = _item_obj(db, uid, item_id)
    d = i.option.decision
    _require_draft(d)
    repo.delete(db, i)
    db.refresh(d)
    return detail(d)


# ---------- outcomes ----------
def save_outcome(db, uid, decision_id, note, rating) -> dict:
    d = _decision(db, uid, decision_id)
    if d.status != "Decided":  # BR-23
        raise ServiceError(409, "Save a final decision before recording its outcome.")
    before = _begin_versioned(db, d)
    if d.outcome:
        d.outcome.note = note
        d.outcome.rating = rating
        d.outcome.reviewed_at = utcnow()  # BR-25
    else:
        db.add(Outcome(decision_id=d.id, note=note, rating=rating))
    return _commit_versioned(db, d, uid, before)
