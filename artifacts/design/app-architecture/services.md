# Services

| Service | Responsibility | Orchestrates |
|---|---|---|
| AuthService | Registration, login, token issue and verification | UserRepo, password hasher, JWT |
| DecisionService | Decision lifecycle: CRUD, list/filter/search, finalize (requires 2+ options and a chosen option from this decision), derived status (Draft / Decided / Reviewed) | DecisionRepo, OptionRepo, ScoringService, OutcomeRepo |
| OptionService | Options and pros/cons CRUD with weight validation (integer 1-5) and ownership checks | OptionRepo, ProConRepo, DecisionRepo |
| ScoringService | Pure computation of scores and ranking on every read; no stored scores | none |
| OutcomeService | Create/edit outcome only on Decided decisions | DecisionRepo, OutcomeRepo |

## Orchestration patterns
- Every service method receives the authenticated user and scopes data by owner; other users' records return 404.
- Read of a decision: DecisionService loads options and pros/cons, calls ScoringService, derives status, returns DecisionDetail.
- Finalize: validate -> set chosen option, rationale, decision date, status Decided.
- Outcome: allowed only when status is Decided; presence of an outcome makes the decision display as Reviewed.
