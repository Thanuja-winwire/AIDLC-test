# Components: Decision Journal (Version 2 — adds Versioning)

Style: layered monolith. REST API (routers -> services -> repositories) plus a separate single-page frontend. JWT bearer auth. Scores computed in the backend on every read. "Reviewed" is derived (Decided + outcome present). Version snapshots are stored as one JSON document per version row. The diff is computed in the frontend.

## Backend
| Component | Responsibility | Interface |
|---|---|---|
| AuthModule | Register, login, password hashing, JWT issue/verify, current-user dependency | `/auth/*` |
| DecisionModule | Decision CRUD, list with status filter and title search, finalize. V2: calls VersioningModule after significant changes; delete also removes the decision's versions | `/decisions/*` |
| OptionModule | Option CRUD and pro/con CRUD. V2: option add/remove calls VersioningModule; pro/con edits do not | `/decisions/{id}/options/*` |
| ScoringModule | Compute option scores and ranking from pros/cons | internal |
| OutcomeModule | Record/edit outcome for a Decided decision. V2: calls VersioningModule on save or change | `/decisions/{id}/outcome` |
| **VersioningModule (new)** | Build a full-state snapshot (title, context, status, options with pros/cons and weights, final choice, rationale, outcome) and append an immutable DecisionVersion row with sequential number, timestamp, author and change summary. Called by other services inside their transaction. Creates version 1 lazily for pre-existing decisions (migration, FR-17) | internal |
| **VersionHistoryModule (new)** | Read-only access to versions: list a decision's versions, get one version's snapshot. Owner-scoped. No edit or delete of individual versions | `GET /decisions/{id}/versions`, `GET /decisions/{id}/versions/{n}` |
| **RestoreModule (new)** | Restore a chosen version: reapply its snapshot as the current decision state and append a new version "Restored from version N". Never modifies existing versions. Rejected for the current version | `POST /decisions/{id}/versions/{n}/restore` |
| Repositories | Persistence for User, Decision, Option, ProCon, Outcome and DecisionVersion (insert and read only); always scoped by owner | internal |

There is no backend DiffModule: per the approved plan, the diff is computed in the frontend from two fetched snapshots.

## Frontend (SPA)
| Component | Responsibility |
|---|---|
| AuthPages | Login and register forms, token storage |
| DecisionListPage | History list, status filter, title search, empty/loading/error states |
| DecisionEditorPage | Edit decision, manage options and weighted pros/cons, live score display. V2: link to version history |
| ComparePanel | Side-by-side options with pros, cons, scores, ranking |
| FinalizeDialog | Pick final option and rationale |
| OutcomeForm | Outcome note and rating on Decided decisions |
| ConfirmDialog | V2: delete confirmation states that version history is also deleted |
| **VersionHistoryPage (new)** | List versions (number, date/time, author, change summary), open one read-only, select two to compare; designed empty, loading and error states |
| **VersionViewer (new)** | Read-only rendering of one version snapshot |
| **VersionDiffView (new)** | Side-by-side diff of two versions with added, removed and changed items highlighted (fields, options, pros/cons, final choice, outcome) |
| **diff utility (new)** | Pure function comparing two snapshots into a structured diff; fetches both snapshots then runs locally |
| **RestoreDialog (new)** | Confirm restore of a version; restore button disabled on the current version |
| ApiClient | HTTP wrapper, attaches Authorization header, handles 401. V2: version list, get, restore helpers |
