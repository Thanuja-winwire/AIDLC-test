"""Version history reads and restore (BR-36..BR-40). Versions are never edited or deleted."""
from datetime import datetime

from sqlalchemy.orm import Session

from app import repositories as repo
from app import versioning
from app.models import DecisionVersion, Option, Outcome, ProCon
from app.services import ServiceError, _decision, detail


def _iso(dt):
    return dt.isoformat() + "Z" if dt else None


def _parse(s):
    return datetime.fromisoformat(s.rstrip("Z")) if s else None


def _meta(v: DecisionVersion, current: int) -> dict:
    return {
        "version_number": v.version_number,
        "created_at": _iso(v.created_at),
        "author_email": v.author.email if v.author else None,
        "change_summary": v.change_summary,
        "restored_from": v.restored_from,
        "is_current": v.version_number == current,
    }


def _ensure(db: Session, d):
    versioning.ensure_baseline(db, d)
    db.commit()


def list_versions(db: Session, uid: int, decision_id: int) -> list[dict]:
    d = _decision(db, uid, decision_id)
    _ensure(db, d)
    current = repo.max_version_number(db, d.id)
    return [_meta(v, current) for v in repo.list_versions(db, d.id)]


def get_version(db: Session, uid: int, decision_id: int, number: int) -> dict:
    d = _decision(db, uid, decision_id)
    _ensure(db, d)
    v = repo.get_version(db, d.id, number)
    if not v:
        raise ServiceError(404, "Version not found")
    out = _meta(v, repo.max_version_number(db, d.id))
    out["snapshot"] = v.snapshot
    return out


def restore(db: Session, uid: int, decision_id: int, number: int) -> dict:
    d = _decision(db, uid, decision_id)
    versioning.ensure_baseline(db, d)
    current = repo.max_version_number(db, d.id)
    v = repo.get_version(db, d.id, number)
    if not v:
        raise ServiceError(404, "Version not found")
    if number == current:
        raise ServiceError(409, "This is already the current version.")  # BR-39
    snap = v.snapshot

    d.title = snap["title"]
    d.description = snap["description"]
    d.status = snap["status"]
    d.rationale = snap["rationale"]
    d.decided_at = _parse(snap["decided_at"])

    wanted = {o["key"] for o in snap["options"]}
    existing = {o.id: o for o in d.options}
    for oid, opt in existing.items():
        if oid not in wanted:
            db.delete(opt)
    db.flush()

    final_id = None
    for o in snap["options"]:
        opt = existing.get(o["key"])
        if opt is None:
            taken = db.get(Option, o["key"])
            opt = Option(decision_id=d.id) if taken else Option(id=o["key"], decision_id=d.id)
            db.add(opt)
        opt.name = o["name"]
        opt.notes = o["notes"]
        opt.position = o["position"]
        opt.items = [ProCon(type=i["type"], text=i["text"], weight=i["weight"]) for i in o["pros_cons"]]
        db.flush()
        if o["key"] == snap["final_option_key"]:
            final_id = opt.id
    d.final_option_id = final_id

    out = snap["outcome"]
    if out is None and d.outcome is not None:
        db.delete(d.outcome)
    elif out is not None:
        if d.outcome is None:
            db.add(Outcome(decision_id=d.id, note=out["note"], rating=out["rating"],
                           reviewed_at=_parse(out["reviewed_at"])))
        else:
            d.outcome.note = out["note"]
            d.outcome.rating = out["rating"]
            d.outcome.reviewed_at = _parse(out["reviewed_at"])

    versioning.record_version(db, d, uid, f"Restored from version {number}", restored_from=number)
    db.commit()
    db.refresh(d)
    return detail(d)
