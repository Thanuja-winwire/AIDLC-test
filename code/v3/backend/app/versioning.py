"""Version snapshots, change summaries and version recording.

Nothing here commits. Callers add a version in the same session/transaction as
the change it records and commit once (BR-33).
"""
from sqlalchemy.orm import Session

from app import repositories as repo
from app.models import Decision, DecisionVersion

MAX_SUMMARY = 500


def _iso(dt):
    return dt.isoformat() + "Z" if dt else None


def snapshot(d: Decision) -> dict:
    """Full state of a decision as a JSON-safe dict (see domain-entities-2.md)."""
    final = next((o for o in d.options if o.id == d.final_option_id), None)
    return {
        "title": d.title,
        "description": d.description or "",
        "status": d.status,
        "rationale": d.rationale or "",
        "decided_at": _iso(d.decided_at),
        "final_option_key": final.id if final else None,
        "options": [
            {
                "key": o.id,
                "name": o.name,
                "notes": o.notes or "",
                "position": o.position,
                "pros_cons": [{"type": i.type, "text": i.text, "weight": i.weight} for i in o.items],
            }
            for o in d.options
        ],
        "outcome": (
            {"note": d.outcome.note, "rating": d.outcome.rating, "reviewed_at": _iso(d.outcome.reviewed_at)}
            if d.outcome
            else None
        ),
    }


def _clip(text: str, n: int = 60) -> str:
    text = (text or "").strip()
    return text if len(text) <= n else text[: n - 1] + "…"


def significant_changes(old: dict, new: dict) -> list[str]:
    """Human-readable list of BR-27 significant changes between two snapshots.

    Pro/con edits and option renames/notes edits are intentionally ignored (BR-28).
    """
    changes: list[str] = []
    if old["title"] != new["title"]:
        changes.append("Title changed")
    if old["description"] != new["description"]:
        changes.append("Description changed")

    old_opts = {o["key"]: o for o in old["options"]}
    new_opts = {o["key"]: o for o in new["options"]}
    for key, o in new_opts.items():
        if key not in old_opts:
            changes.append(f"Option added: {_clip(o['name'])}")
    for key, o in old_opts.items():
        if key not in new_opts:
            changes.append(f"Option removed: {_clip(o['name'])}")

    if old["status"] != new["status"] or old["final_option_key"] != new["final_option_key"]:
        if new["final_option_key"] is not None:
            name = new_opts.get(new["final_option_key"], {}).get("name", "")
            changes.append(f"Final decision saved: {_clip(name)}")
        else:
            changes.append("Final decision cleared")

    if old["outcome"] is None and new["outcome"] is not None:
        changes.append("Outcome recorded")
    elif old["outcome"] is not None and new["outcome"] is not None:
        if old["outcome"]["note"] != new["outcome"]["note"] or old["outcome"]["rating"] != new["outcome"]["rating"]:
            changes.append("Outcome edited")
    return changes


def summarize(changes: list[str]) -> str:
    text = "; ".join(changes)
    return text if len(text) <= MAX_SUMMARY else text[: MAX_SUMMARY - 1] + "…"


def current_version_number(db: Session, d: Decision) -> int:
    return repo.max_version_number(db, d.id)


def record_version(
    db: Session, d: Decision, author_id: int, summary: str, restored_from: int | None = None, created_at=None
) -> DecisionVersion:
    """Append the next sequential version (BR-30). Flushes but never commits."""
    db.flush()  # make new option ids visible to the snapshot
    db.expire(d, ["options", "outcome"])
    number = repo.max_version_number(db, d.id) + 1
    v = DecisionVersion(
        decision_id=d.id,
        version_number=number,
        author_user_id=author_id,
        change_summary=summary,
        restored_from=restored_from,
        snapshot=snapshot(d),
    )
    if created_at is not None:
        v.created_at = created_at
    db.add(v)
    db.flush()
    return v


def ensure_baseline(db: Session, d: Decision) -> DecisionVersion | None:
    """BR-35: give a pre-versioning decision a version 1 from its current state.

    Call this BEFORE applying a change so version 1 captures the prior state.
    Returns the new baseline version, or None if versions already exist.
    """
    if repo.max_version_number(db, d.id) > 0:
        return None
    return record_version(db, d, d.owner_id, "Initial version (migrated)", created_at=d.created_at)


def record_if_changed(db: Session, d: Decision, author_id: int, before: dict) -> DecisionVersion | None:
    """Record one version if the change since `before` is significant (BR-27, BR-31, BR-32)."""
    db.flush()
    db.expire(d, ["options", "outcome"])
    changes = significant_changes(before, snapshot(d))
    if not changes:
        return None
    return record_version(db, d, author_id, summarize(changes))
