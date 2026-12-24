# Domain Entities (Version 2): decision-journal

## User
| Field | Rule |
|---|---|
| id | unique identifier |
| email | unique, case-insensitive, valid email format |
| password_hash | hashed; plaintext never stored or returned |
| created_at | timestamp |

## Decision
| Field | Rule |
|---|---|
| id | unique identifier |
| owner_id | references User; all access is owner-scoped |
| title | required, max 200 chars |
| description | optional, max 5,000 chars |
| status | Draft or Decided (stored) |
| final_option_id | null while Draft; set when Decided; must be one of the decision's options |
| rationale | optional, max 2,000 chars |
| created_at | timestamp |
| decided_at | null while Draft; set on finalize |

Derived: `display_status` = Reviewed when status is Decided and an Outcome exists; otherwise the stored status. Derived: `current_version` = highest version_number of the decision's versions.

## Option
| Field | Rule |
|---|---|
| id | unique identifier |
| decision_id | references Decision |
| name | required, max 200 chars |
| notes | optional |
| position | display order (creation order) |

Derived: `score`, `rank` (computed on every read, never stored).

## ProCon
| Field | Rule |
|---|---|
| id | unique identifier |
| option_id | references Option |
| type | pro or con |
| text | required, max 300 chars |
| weight | integer 1-5 |

## Outcome
| Field | Rule |
|---|---|
| id | unique identifier |
| decision_id | one-to-one with a Decided Decision |
| note | required, max 2,000 chars |
| rating | good, neutral or bad |
| reviewed_at | set on first save, updated on edit |

## DecisionVersion (new)
| Field | Rule |
|---|---|
| id | unique identifier |
| decision_id | references Decision; versions are removed only when the decision is deleted |
| version_number | integer starting at 1, sequential per decision, no gaps, unique per decision |
| created_at | timestamp when the version was recorded |
| author_user_id | references User; always the decision owner |
| change_summary | short text, e.g. "Title changed", "Option added: X", "Restored from version 3" |
| restored_from | optional version number when created by restore |
| snapshot | immutable JSON document of the full decision state (see below) |

Immutable: no field is ever updated after insert, and individual versions are never deleted.

## Snapshot shape
```
snapshot:
  title, description, status, rationale, decided_at
  final_option_key        (key of the chosen option within this snapshot, or null)
  options: [ { key, name, notes, position,
               pros_cons: [ { type, text, weight } ] } ]
  outcome: null | { note, rating, reviewed_at }
```
- `key` is a stable identifier of the option inside the snapshot (the option id at the time), used by the diff to match the same option across versions and by restore to remap the final choice.
- Scores and ranks are not stored in the snapshot; they are derived when a snapshot is viewed.

## Relationships
User 1-N Decision. Decision 1-N Option. Option 1-N ProCon. Decision 0..1 Outcome. Decision 0..1 final Option. Decision 1-N DecisionVersion (append-only); each version's author is a User.
