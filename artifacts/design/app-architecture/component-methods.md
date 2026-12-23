# Component Methods

Detailed business rules are defined in Functional Design.

## AuthModule
- `register(email, password) -> User`
- `login(email, password) -> TokenResponse`
- `get_current_user(token) -> User` (raises 401)

## DecisionModule
- `create(user, data) -> Decision`
- `get(user, decision_id) -> DecisionDetail` (includes scored options, derived status)
- `update(user, decision_id, data) -> Decision`
- `delete(user, decision_id) -> None`
- `list(user, status?, search?) -> list[DecisionSummary]`
- `finalize(user, decision_id, option_id, rationale?) -> Decision`

## OptionModule
- `add_option(user, decision_id, data) -> Option`
- `update_option(user, option_id, data) -> Option`
- `remove_option(user, option_id) -> None`
- `add_procon(user, option_id, type, text, weight) -> ProCon`
- `update_procon(user, procon_id, data) -> ProCon`
- `remove_procon(user, procon_id) -> None`

## ScoringModule
- `score_option(option) -> int` (sum pro weights - sum con weights)
- `rank_options(options) -> list[ScoredOption]`

## OutcomeModule
- `set_outcome(user, decision_id, note, rating) -> Outcome` (create or edit)
- `get_outcome(user, decision_id) -> Outcome | None`

## Repositories
- `UserRepo`: `add`, `get_by_email`, `get`
- `DecisionRepo`: `add`, `get_for_owner`, `list_for_owner(status, search)`, `update`, `delete`
- `OptionRepo`: `add`, `get_for_owner`, `update`, `delete`
- `ProConRepo`: `add`, `get_for_owner`, `update`, `delete`
- `OutcomeRepo`: `upsert`, `get_by_decision`

## Frontend ApiClient
- `request(method, path, body?) -> json`; `login`, `register`, `logout`
- Resource helpers mirroring the endpoints above.
