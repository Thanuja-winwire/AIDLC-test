# Component Dependencies (Version 2 — adds Versioning)

## Dependency matrix (row depends on column)
| | Auth | Decision | Option | Scoring | Outcome | Version | Repos |
|---|---|---|---|---|---|---|---|
| AuthModule | - | | | | | | X |
| DecisionModule | X | - | | X | X | X | X |
| OptionModule | X | | - | | | X | X |
| ScoringModule | | | | - | | | |
| OutcomeModule | X | | | | - | X | X |
| VersioningModule | | | | | | - | X |
| VersionHistoryModule | X | | | | | X | X |
| RestoreModule | X | | | | | X | X |
| Frontend | HTTP | HTTP | HTTP | via read | HTTP | HTTP (history, restore); diff local | |

## Communication patterns
- Frontend to backend: REST/JSON over HTTP, `Authorization: Bearer <JWT>`.
- Routers call services; services call repositories; repositories use the database. No upward calls.
- VersionService is called by DecisionService, OptionService, OutcomeService and RestoreService, passing their session so the version commits in the same transaction. VersionService does not call those services (no cycles).
- Scoring remains a pure function.
- Diff runs in the frontend: it fetches two snapshots via the version endpoints and compares them locally.

## Data flow
```
Update:  SPA -> Router -> Decision/Option/Outcome Service -> Repo (change)
                                   |-> VersionService -> DecisionVersionRepo (same txn) -> DB
History: SPA -> Router -> VersionService -> DecisionVersionRepo -> DB
Compare: SPA -> fetch version A + version B -> diff utility -> VersionDiffView
Restore: SPA -> Router -> RestoreService -> Repos (reapply) + VersionService (new version) -> DB
```
