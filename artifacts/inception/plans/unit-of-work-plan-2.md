# Unit of Work Plan (Version 2)

Decision: versioning (US-10 to US-14) is part of the same bounded context, shares the same database and is owned by the same team, so the Decision Journal stays a single unit. Versioning is added as a new `versioning` module inside the existing unit, and built into `code/v2/`. No open questions affect the decomposition.

## Decisions carried from earlier versions
| Decision | Outcome |
|---|---|
| Single deployable unit | decision-journal, one app and one database |
| Code organization | Single project under `code/` (version 2 changes go in `code/v2/`) |

## Steps
- [x] Assess story grouping, dependencies, ownership and domain boundaries for US-1 to US-14: one bounded context, no separate scaling needs
- [x] Generate `inception/units/unit-of-work-2.md` with the added versioning module
- [x] Generate `inception/units/unit-of-work-dependency-2.md`
- [x] Generate `inception/units/unit-of-work-story-map-2.md` mapping US-1 to US-14
- [x] Validate boundaries; all stories US-1 to US-14 assigned
