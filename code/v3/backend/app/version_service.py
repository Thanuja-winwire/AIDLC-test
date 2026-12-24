"""Version history reads and restore (BR-36..BR-40). Versions are never edited or deleted.

v3: GET reads never write (a virtual baseline is returned for decisions with no
stored versions), the list is paginated, snapshots are normalized for legacy
compatibility, and restore is validated first and applied atomically.
"""
from datetime import datetime

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import repositories as repo
from app import versioning
from app.models import DecisionVersion, Option, Outcome, ProCon, User
from app.services import ServiceError, _decision, conflict, detail


def _iso(dt):
    return dt.isoformat() + "Z" if dt else None


def _parse(s):
    return datetime.fromisoformat(s.rstrip("Z")) if s else None


def _author_email(db: Session, v: DecisionVersion):
    user = db.get(User, v.author_user_id)
    return user.email if user else None


def _meta(db: Session, v: DecisionVersion, current: int) -> dict:
    return {
        "version_number": v.version_number,
        "created_at": _iso(v.created_at),
        "author_email": _author_email(db, v),
        "change_summary": v.change_summary,
        "restored_from": v.restored_from,
        "is_current": v.version_number == current,
    }


def _readable_snapshot(snap) -> dict:
    """Normalized snapshot; a malformed legacy one is returned as stored rather than failing a read."""
    try:
        return versioning.normalize_snapshot(snap)
    except versioning.InvalidSnapshot:
        return snap


def list_versions_page(
    db: Session, uid: int, decision_id: int, limit: int | None = None, offset: int = 0
) -> tuple[list[dict], int]:
    """Return (page, total). Read-only: never writes."""
    d = _decision(db, uid, decision_id)
    total = repo.count_versions(db, d.id)
    if total == 0:
        virtual = versioning.virtual_baseline(d)
        rows = [virtual][offset:]
        if limit is not None:
            rows = rows[:limit]
        return [_meta(db, v, 1) for v in rows], 1
    current = repo.max_version_number(db, d.id)
    return [_meta(db, v, current) for v in repo.list_versions(db, d.id, limit, offset)], total


def list_versions(db: Session, uid: int, decision_id: int) -> list[dict]:
    return list_versions_page(db, uid, decision_id)[0]


def get_version(db: Session, uid: int, decision_id: int, number: int) -> dict:
    d = _decision(db, uid, decision_id)
    if repo.count_versions(db, d.id) == 0:
        if number != 1:
            raise ServiceError(404, "Version not found")
        v = versioning.virtual_baseline(d)
        current = 1
    else:
        v = repo.get_version(db, d.id, number)
        if not v:
            raise ServiceError(404, "Version not found")
        current = repo.max_version_number(db, d.id)
    out = _meta(db, v, current)
    out["snapshot"] = _readable_snapshot(v.snapshot)
    return out


def _apply_snapshot(db: Session, d, snap: dict) -> None:
    """Replace the decision's content with a normalized snapshot. Caller commits or rolls back."""
    d.title = snap["title"]
    d.description = snap["description"]
    d.status = snap["status"]
    d.rationale = snap["rationale"]
    d.decided_at = _parse(snap["decided_at"])

    by_sid = {o.stable_id: o for o in d.options}
    by_id = {o.id: o for o in d.options}
    matched: dict[str, Option] = {}
    used: set[int] = set()
    for o in snap["options"]:
        sid = o["stable_id"]
        opt = by_sid.get(sid)
        # v2 snapshots have no stable ids: fall back to the option id of this decision only.
        if opt is None and sid.startswith("legacy-") and o["key"] in by_id:
            opt = by_id[o["key"]]
        if opt is not None and opt.id not in used:
            matched[sid] = opt
            used.add(opt.id)

    d.final_option_id = None
    for opt in list(d.options):
        if opt.id not in used:
            db.delete(opt)
    db.flush()

    final_opt = None
    for o in snap["options"]:
        sid = o["stable_id"]
        opt = matched.get(sid)
        if opt is None:
            # Never reuse an id from the snapshot: it may belong to another decision.
            kwargs = {} if sid.startswith("legacy-") else {"stable_id": sid}
            opt = Option(decision_id=d.id, **kwargs)
            db.add(opt)
        opt.name = o["name"]
        opt.notes = o["notes"]
        opt.position = o["position"]
        opt.items = [ProCon(type=i["type"], text=i["text"], weight=i["weight"]) for i in o["pros_cons"]]
        db.flush()
        if sid == snap["final_option_stable_id"]:
            final_opt = opt
    d.final_option_id = final_opt.id if final_opt else None

    out = snap["outcome"]
    if out is None and d.outcome is not None:
        db.delete(d.outcome)
    elif out is not None:
        reviewed = _parse(out["reviewed_at"])
        if d.outcome is None:
            kw = {"reviewed_at": reviewed} if reviewed else {}
            db.add(Outcome(decision_id=d.id, note=out["note"], rating=out["rating"], **kw))
        else:
            d.outcome.note = out["note"]
            d.outcome.rating = out["rating"]
            if reviewed:
                d.outcome.reviewed_at = reviewed


def restore(
    db: Session, uid: int, decision_id: int, number: int, expected_version: int | None = None
) -> dict:
    d = _decision(db, uid, decision_id)
    try:
        versioning.ensure_baseline(db, d)
    except IntegrityError:
        raise conflict(db)
    current = repo.max_version_number(db, d.id)
    if expected_version is not None and expected_version != current:
        db.rollback()
        raise conflict(db)
    v = repo.get_version(db, d.id, number)
    if not v:
        db.rollback()
        raise ServiceError(404, "Version not found")
    if number == current:
        db.rollback()
        raise ServiceError(409, "This is already the current version.")  # BR-39

    # Validate before changing anything.
    try:
        snap = versioning.normalize_snapshot(v.snapshot)
        if snap["status"] == "Decided" and snap["final_option_stable_id"] is None:
            raise versioning.InvalidSnapshot("Snapshot is decided but has no final option")
        _parse(snap["decided_at"])
        if snap["outcome"]:
            _parse(snap["outcome"]["reviewed_at"])
    except (versioning.InvalidSnapshot, ValueError):
        db.rollback()
        raise ServiceError(409, f"Version {number} is damaged and cannot be restored. Nothing was changed.")

    try:
        _apply_snapshot(db, d, snap)
        versioning.record_version(db, d, uid, f"Restored from version {number}", restored_from=number)
        db.commit()
    except IntegrityError:
        raise conflict(db)
    except Exception:
        db.rollback()  # all or nothing
        raise
    db.refresh(d)
    return detail(d)
