# Functional Design Plan (Version 2): decision-journal (single unit)

## Scope
Detailed business logic, domain entities and business rules for US-1 to US-14 (FR-1 to FR-17), building on app-architecture-2.md. This version adds immutable decision versions: automatic snapshots, history, read-only view, diff, restore, delete with history, and baseline migration. Technology-agnostic. A frontend components document is included.

## Steps
- [x] Analyze unit context and story map (unit-of-work-2.md, stories-2.md, specs-2.md)
- [x] Review earlier decisions (below); no new questions needed
- [x] Update `functional-design/domain-entities-2.md` (adds DecisionVersion, snapshot shape)
- [x] Update `functional-design/business-rules-2.md` (adds BR-27 onward)
- [x] Update `functional-design/business-logic-model-2.md` (adds versioning, history, diff, restore, migration flows)
- [x] Update `functional-design/frontend-components-2.md` (adds history, viewer, diff, restore)

## Decisions carried from earlier versions
| Topic | Decision |
|---|---|
| Decided decisions | Options and pros/cons locked (BR-11, BR-12) |
| Deleting | Chosen option cannot be deleted; a decision can be deleted after confirmation |
| Ties | Tied options share a rank; any option may be chosen |
| Text limits | Title 200, description 5,000, pro/con 300, rationale and outcome note 2,000 |
| Passwords | Unique email; minimum 8 characters |
| Outcome | Can be edited, not removed |
| Snapshot storage | One row per version, full state as a JSON document |
| Diff location | Computed in the frontend from two snapshots |
| Version creation | Explicit service calls inside the same transaction |
| Restore button | Disabled on the current version |
| Story granularity | One story per versioning capability |
