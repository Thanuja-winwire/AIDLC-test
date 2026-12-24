# Services (Version 2 — adds Versioning)

| Service | Responsibility | Orchestrates |
|---|---|---|
| AuthService | Registration, login, token issue and verification | UserRepo, password hasher, JWT |
| DecisionService | Decision lifecycle: CRUD, list/filter/search, finalize, derived status. V2: calls VersionService after title/context edits, creation and finalize; delete removes versions | DecisionRepo, OptionRepo, ScoringService, OutcomeRepo, VersionService, DecisionVersionRepo |
| OptionService | Options and pros/cons CRUD with weight validation. V2: calls VersionService on option add/remove only | OptionRepo, ProConRepo, DecisionRepo, VersionService |
| ScoringService | Pure computation of scores and ranking; no stored scores | none |
| OutcomeService | Create/edit outcome only on Decided decisions. V2: calls VersionService on save or change | DecisionRepo, OutcomeRepo, VersionService |
| **VersionService (new)** | Build snapshots, append immutable versions, generate change summaries, create baseline version 1 for existing decisions, list and read versions (owner-scoped) | DecisionVersionRepo, DecisionRepo, OptionRepo, OutcomeRepo |
| **RestoreService (new)** | Reapply a chosen snapshot to the live decision and append a "Restored from version N" version | DecisionRepo, OptionRepo, ProConRepo, OutcomeRepo, VersionService |

DiffService is not a backend service: the frontend computes the diff after fetching two snapshots (approved plan answer Q2).

## Orchestration patterns
- Every service method receives the authenticated user and scopes data by owner; other users' records return 404, including version endpoints.
- **Atomic versioning (Q3 = explicit call):** Decision, Option and Outcome services call `VersionService.record_version` inside the same database transaction as the change. If either fails, both roll back. No ORM event hooks.
- **Significant changes that call VersionService:** decision create, title/context edit, option add, option remove, finalize or change of final decision, outcome save or change. Pro/con text or weight edits and option renames do not.
- **Baseline (FR-17):** on first access to a decision with no versions, `ensure_baseline` writes version 1 from the current state before any new version.
- **Snapshot storage (Q1 = JSON):** one `DecisionVersion` row per version with the full state in a single JSON column. Rows are insert and read only.
- **Restore:** validate owner and that the target is not the current version -> in one transaction, replace options/pros/cons, status, final choice, rationale and outcome from the snapshot -> record a new version. Older versions are untouched.
- **Delete:** DecisionService deletes the decision and all its versions in one transaction.
- Read of a decision: DecisionService loads options and pros/cons, calls ScoringService, derives status, returns DecisionDetail.
