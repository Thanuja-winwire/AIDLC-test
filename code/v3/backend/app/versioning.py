"""Version snapshots, change summaries and version recording.

Nothing here commits. Callers add a version in the same session/transaction as
the change it records and commit once (BR-33).

v3: options carry a permanent `stable_id`; snapshots from v2 (no stable_id) are
accepted through `normalize_snapshot`.
"""
from sqlalchemy.orm import Session

from app import repositories as repo
from app.models import Decision, DecisionVersion

MAX_SUMMARY = 500
BASELINE_SUMMARY = "Initial version (migrated)"


class InvalidSnapshot(ValueError):
    """A stored snapshot is malformed and cannot be restored."""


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
        "final_option_stable_id": final.stable_id if final else None,
        "options": [
            {
                "key": o.id,
                "stable_id": o.stable_id,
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


def normalize_snapshot(snap) -> dict:
    """Return a complete snapshot with defaults filled in (legacy compatible).

    Raises InvalidSnapshot if the structure is unusable. Does not mutate input.
    """
    if not isinstance(snap, dict):
        raise InvalidSnapshot("Snapshot is not an object")
    title = snap.get("title")
    if not isinstance(title, str) or not title.strip():
        raise InvalidSnapshot("Snapshot has no title")
    raw_opts = snap.get("options") or []
    if not isinstance(raw_opts, list):
        raise InvalidSnapshot("Snapshot options are malformed")

    options: list[dict] = []
    seen: set[str] = set()
    for idx, o in enumerate(raw_opts):
        if not isinstance(o, dict) or not isinstance(o.get("name"), str):
            raise InvalidSnapshot("Snapshot contains a malformed option")
        key = o.get("key")
        sid = o.get("stable_id") or (f"legacy-{key}" if key is not None else f"legacy-idx-{idx}")
        if sid in seen:
            raise InvalidSnapshot("Snapshot contains duplicate option identities")
        seen.add(sid)
        items = []
        for pc in o.get("pros_cons") or []:
            if (
                not isinstance(pc, dict)
                or pc.get("type") not in ("pro", "con")
                or not isinstance(pc.get("text"), str)
                or not isinstance(pc.get("weight"), int)
            ):
                raise InvalidSnapshot("Snapshot contains a malformed pro/con")
            items.append({"type": pc["type"], "text": pc["text"], "weight": pc["weight"]})
        options.append(
            {
                "key": key,
                "stable_id": sid,
                "name": o["name"],
                "notes": o.get("notes") or "",
                "position": o.get("position") if isinstance(o.get("position"), int) else idx,
                "pros_cons": items,
            }
        )

    final_sid = snap.get("final_option_stable_id")
    final_key = snap.get("final_option_key")
    if final_sid is None and final_key is not None:
        match = next((o for o in options if o["key"] == final_key), None)
        final_sid = match["stable_id"] if match else None
    if final_sid is not None and final_sid not in seen:
        raise InvalidSnapshot("Snapshot final option does not exist in its options")

    outcome = snap.get("outcome")
    if outcome is not None:
        if not isinstance(outcome, dict) or outcome.get("rating") not in ("good", "neutral", "bad"):
            raise InvalidSnapshot("Snapshot outcome is malformed")
        outcome = {
            "note": outcome.get("note") or "",
            "rating": outcome["rating"],
            "reviewed_at": outcome.get("reviewed_at"),
        }

    status = snap.get("status") if snap.get("status") in ("Draft", "Decided") else "Draft"
    return {
        "title": title,
        "description": snap.get("description") or "",
        "status": status,
        "rationale": snap.get("rationale") or "",
        "decided_at": snap.get("decided_at"),
        "final_option_key": final_key,
        "final_option_stable_id": final_sid,
        "options": options,
        "outcome": outcome,
    }


def _clip(text: str, n: int = 60) -> str:
    text = (text or "").strip()
    return text if len(text) <= n else text[: n - 1] + "…"


def significant_changes(old: dict, new: dict) -> list[str]:
    """Human-readable list of BR-27 significant changes between two snapshots.

    Options are matched by stable identity. Pro/con edits and option
    renames/notes edits are intentionally ignored (BR-28).
    """
    old = normalize_snapshot(old)
    new = normalize_snapshot(new)
    changes: list[str] = []
    if old["title"] != new["title"]:
        changes.append("Title changed")
    if old["description"] != new["description"]:
        changes.append("Description changed")

    old_opts = {o["stable_id"]: o for o in old["options"]}
    new_opts = {o["stable_id"]: o for o in new["options"]}
    for sid, o in new_opts.items():
        if sid not in old_opts:
            changes.append(f"Option added: {_clip(o['name'])}")
    for sid, o in old_opts.items():
        if sid not in new_opts:
            changes.append(f"Option removed: {_clip(o['name'])}")

    if old["status"] != new["status"] or old["final_option_stable_id"] != new["final_option_stable_id"]:
        if new["final_option_stable_id"] is not None:
            name = new_opts.get(new["final_option_stable_id"], {}).get("name", "")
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
    """Append the next sequential version (BR-30). Flushes but never commits.

    A concurrent writer taking the same number violates the unique constraint on
    flush/commit; the service layer turns that into a 409.
    """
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
    return record_version(db, d, d.owner_id, BASELINE_SUMMARY, created_at=d.created_at)


def virtual_baseline(d: Decision) -> DecisionVersion:
    """In-memory version 1 for a decision with no stored versions. Never added to a session."""
    return DecisionVersion(
        decision_id=d.id,
        version_number=1,
        created_at=d.created_at,
        author_user_id=d.owner_id,
        change_summary=BASELINE_SUMMARY,
        restored_from=None,
        snapshot=snapshot(d),
    )


def record_if_changed(db: Session, d: Decision, author_id: int, before: dict) -> DecisionVersion | None:
    """Record one version if the change since `before` is significant (BR-27, BR-31, BR-32)."""
    db.flush()
    db.expire(d, ["options", "outcome"])
    changes = significant_changes(before, snapshot(d))
    if not changes:
        return None
    return record_version(db, d, author_id, summarize(changes))
