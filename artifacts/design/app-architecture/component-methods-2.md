# Component Methods (Version 2 — adds Versioning)

Detailed business rules are defined in Functional Design.

## AuthModule
- `register(email, password) -> User`
- `login(email, password) -> TokenResponse`
- `get_current_user(token) -> User` (raises 401)

## DecisionModule
- `create(user, data) -> Decision` (V2: also writes version 1)
- `get(user, decision_id) -> DecisionDetail` (V2: ensures version 1 exists for pre-existing decisions)
- `update(user, decision_id, data) -> Decision` (V2: title/context change creates a version)
- `delete(user, decision_id) -> None` (V2: also deletes all versions)
- `list(user, status?, search?) -> list[DecisionSummary]`
- `finalize(user, decision_id, option_id, rationale?) -> Decision` (V2: creates a version)

## OptionModule
- `add_option(user, decision_id, data) -> Option` (V2: creates a version)
- `update_option(user, option_id, data) -> Option` (no version)
- `remove_option(user, option_id) -> None` (V2: creates a version)
- `add_procon`, `update_procon`, `remove_procon` (unchanged; no version)

## ScoringModule
- `score_option(option) -> int`
- `rank_options(options) -> list[ScoredOption]`

## OutcomeModule
- `set_outcome(user, decision_id, note, rating) -> Outcome` (V2: creates a version)
- `get_outcome(user, decision_id) -> Outcome | None`

## VersioningModule (new)
- `build_snapshot(decision) -> dict` (full state as a JSON-serializable document)
- `record_version(session, decision, user, summary) -> DecisionVersion` (append only; next sequential number; runs in the caller's transaction)
- `ensure_baseline(session, decision, user) -> DecisionVersion | None` (creates version 1 from current state if none exists)
- `summarize_change(previous_snapshot, new_snapshot) -> str`

## VersionHistoryModule (new)
- `list_versions(user, decision_id) -> list[VersionSummary]` (number, created_at, author, summary)
- `get_version(user, decision_id, number) -> VersionDetail` (includes snapshot); 404 if not owner

## RestoreModule (new)
- `restore(user, decision_id, number) -> DecisionDetail` (rejects the current version; reapplies snapshot options, pros/cons, status, final choice, outcome; appends version "Restored from version N"; one transaction)

## Repositories
- `UserRepo`, `DecisionRepo`, `OptionRepo`, `ProConRepo`, `OutcomeRepo`: as before
- `DecisionVersionRepo` (new): `add`, `list_for_decision`, `get_by_number`, `latest`, `delete_all_for_decision`. No update and no single-version delete.

## Frontend
- ApiClient: `listVersions(id)`, `getVersion(id, n)`, `restoreVersion(id, n)`, plus existing helpers.
- diff utility: `diffSnapshots(a, b) -> { fields, options: [{status, pros, cons}], finalChoice, outcome }`
- VersionHistoryPage: select one version to view, or two to compare.
- RestoreDialog: `onConfirm` calls `restoreVersion`.
