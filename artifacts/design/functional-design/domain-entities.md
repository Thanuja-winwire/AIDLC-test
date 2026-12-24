# Domain Entities: decision-journal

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

Derived: `display_status` = Reviewed when status is Decided and an Outcome exists; otherwise the stored status.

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

## Relationships
User 1-N Decision. Decision 1-N Option. Option 1-N ProCon. Decision 0..1 Outcome. Decision 0..1 final Option.
