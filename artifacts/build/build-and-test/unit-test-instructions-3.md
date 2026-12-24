# Unit Test Instructions (version 3)

From `code/v3/backend`: `pytest --cov=app -v`.

## Suites
- v2 suites, unchanged and expected to pass: `tests/test_versioning.py` and all version 1 tests.
- New `tests/test_hardening.py`: read-only GETs, pagination and `X-Total-Count`, stable option ids, legacy (v2) snapshots, damaged snapshots (409, nothing changed), foreign option ids on restore, `expected_version` conflict, version-number race (409 and rollback).
- New `tests/test_config_safety.py`: production config checks (missing/default/short `SECRET_KEY`, CORS `*`, invalid `TOKEN_EXPIRE_MINUTES`) and unchanged development defaults.

## Expected
All tests pass; no v2 test file modified. Note the race test simulates a stale read rather than two real concurrent requests.

## Frontend
No frontend tests exist; `npm run build` in `code/v3/frontend` is the only automated check.
