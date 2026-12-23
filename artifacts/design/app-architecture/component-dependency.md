# Component Dependencies

## Dependency matrix (row depends on column)
| | Auth | Decision | Option | Scoring | Outcome | Repos |
|---|---|---|---|---|---|---|
| AuthModule | - | | | | | X |
| DecisionModule | X | - | | X | X | X |
| OptionModule | X | | - | | | X |
| ScoringModule | | | | - | | |
| OutcomeModule | X | | | | - | X |
| Frontend | HTTP | HTTP | HTTP | via read | HTTP | |

## Communication patterns
- Frontend to backend: REST/JSON over HTTP, `Authorization: Bearer <JWT>`.
- Routers call services; services call repositories; repositories use the database. No upward calls.
- Scoring is a pure function with no dependencies, so it is easy to test.

## Data flow
```
SPA -> ApiClient -> Router -> Service -> Repository -> Database
                       |          |
                  Auth check   ScoringService (on read)
```
