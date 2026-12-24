# Application Architecture Plan: Decision Journal (Version 2 — adds Versioning)

Scope: single unit `decision-journal`; modules auth, decisions, options, scoring, outcomes, ui (FR-1 to FR-9) plus new versioning, version-history and diff, and restore (FR-10 to FR-17). Source: specs-2.md, stories-2.md, unit-of-work-2.md.

## Decisions carried from earlier versions
| Topic | Decision |
|---|---|
| Architectural style | Layered monolith: REST API (routers, services, repositories) plus separate SPA |
| Score computation | Backend ScoringService on every read; no stored scores |
| Reviewed status | Derived: Decided decision with an outcome |
| Authentication | JWT bearer token in the Authorization header |

## Plan Steps
- [ ] Generate components-2.md (add VersioningModule, VersionHistoryModule, RestoreModule, DiffModule, frontend history/compare/restore components)
- [ ] Generate component-methods-2.md
- [ ] Generate services-2.md (VersionService, DiffService, RestoreService; hooks in Decision/Option/Outcome services)
- [ ] Generate component-dependency-2.md
- [ ] Generate app-architecture-2.md (consolidated)
- [ ] Validate completeness and consistency

## Questions

## Question 1
How should a version's snapshot be stored?

A) One row per version with the full decision state serialized as a JSON document in a single column (Recommended: immutable, simple, unaffected by later schema changes)

B) Normalized copy tables (version options, version pros/cons) mirroring the live tables

C) Other (please describe after [Answer]: tag below)

[Answer]: A) One row per version with the full decision state serialized as a JSON document in a single column (Recommended: immutable, simple, unaffected by later schema changes)

## Question 2
Where should the side-by-side diff between two versions be computed?

A) In the backend DiffService, which returns a structured diff (added/removed/changed per field, option, pro/con) that the UI just renders (Recommended)

B) In the frontend, which fetches both snapshots and compares them

C) Other (please describe after [Answer]: tag below)

[Answer]: B) In the frontend, which fetches both snapshots and compares them

## Question 3
How should version creation be triggered so it stays atomic with the update?

A) Explicit call: DecisionService, OptionService and OutcomeService call VersionService inside the same database transaction after a significant change (Recommended)

B) Automatic database/ORM event hooks that create versions on any change

C) Other (please describe after [Answer]: tag below)

[Answer]: A) Explicit call: DecisionService, OptionService and OutcomeService call VersionService inside the same database transaction after a significant change (Recommended)
