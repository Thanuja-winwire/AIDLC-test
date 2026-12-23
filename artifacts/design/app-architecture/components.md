# Components: Decision Journal

Style: layered monolith. REST API (routers -> services -> repositories) plus a separate single-page frontend. JWT bearer auth. Scores computed in the backend on every read. "Reviewed" is derived (Decided + outcome present).

## Backend
| Component | Responsibility | Interface |
|---|---|---|
| AuthModule | Register, login, password hashing, JWT issue/verify, current-user dependency | `/auth/*` |
| DecisionModule | Decision CRUD, list with status filter and title search, finalize | `/decisions/*` |
| OptionModule | Option CRUD and pro/con CRUD within a decision | `/decisions/{id}/options/*` |
| ScoringModule | Compute option scores and ranking from pros/cons | internal, used by Decision/Option read paths |
| OutcomeModule | Record/edit outcome (note, rating) for a Decided decision | `/decisions/{id}/outcome` |
| Repositories | Persistence for User, Decision, Option, ProCon, Outcome; always scoped by owner | internal |

## Frontend (SPA)
| Component | Responsibility |
|---|---|
| AuthPages | Login and register forms, token storage |
| DecisionListPage | History list, status filter, title search, empty/loading/error states |
| DecisionEditorPage | Edit decision, manage options and weighted pros/cons, live score display |
| ComparePanel | Side-by-side options with pros, cons, scores, ranking |
| FinalizeDialog | Pick final option and rationale |
| OutcomeForm | Outcome note and rating on Decided decisions |
| ApiClient | HTTP wrapper, attaches Authorization header, handles 401 |
