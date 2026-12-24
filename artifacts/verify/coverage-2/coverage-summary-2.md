# Coverage Summary - Version 2 (backend)

Overall: **89.25%** line coverage (656 of 735 statements; 79 missed). Frontend coverage is not measured.

| Module | Coverage |
|---|---|
| app/versioning.py | 92% |
| app/version_service.py | 86% |
| app/routers/versions.py | 100% |
| app/repositories.py | 97% |
| app/models.py | 100% |
| app/services.py | 78% |
| app/routers/options.py | 88% |
| app/schemas.py | 90% |
| app/security.py | 85% |
| app/database.py | 75% |

## Gaps
- `services.py` (78%): `update_option`, `update_item` and `delete_item` are never exercised, and `delete_option` is only partly covered.
- `version_service.py` restore: uncovered lines 60, 82-84, 91, 97-99, 102-104 (error and edge branches).
- `versioning.py`: lines 60, 69, 76, 92, 134 uncovered.

Raw files: `artifacts/verify/coverage-2/backend/` (coverage.xml, coverage.json, html/).
