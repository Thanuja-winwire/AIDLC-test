# Coverage Summary — Version 3 (backend)

Overall line coverage: **88.97%** (815 of 916 statements). Branch coverage was not measured.

| Module | Coverage |
|---|---|
| config.py | 100% |
| models.py, deps.py, scoring.py, routers/versions.py, routers/decisions.py, routers/outcomes.py | 100% |
| repositories.py | 97.5% |
| main.py | 96.9% |
| routers/auth.py | 94.1% |
| schemas.py | 90.5% |
| versioning.py | 89.8% |
| routers/options.py | 88.5% |
| security.py | 85.2% |
| version_service.py | 82.5% |
| services.py | 79.8% |
| database.py | 75.9% |

## Gaps
- `services.py`: option update, pro/con update and delete paths are never executed (about 26 lines).
- `version_service.py`: parts of snapshot apply and restore error branches (stale-version and rollback edge paths).
- `database.py`: the `stable_id` migration's already-present and error branches, and `get_db`.
- `versioning.py`: a few malformed-snapshot normalisation branches.

No tests were added to raise these numbers. Frontend coverage is not measured (no frontend tests).
Raw files: `coverage-3/backend/` (committed by the pipeline).
