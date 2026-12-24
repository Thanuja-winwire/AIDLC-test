# Code Summary (Version 3): decision-journal

Code is in `code/v3/`, a copy of `code/v2/`. v1 and v2 are untouched. Nothing has been built, run or tested yet; Verify will do that.

## Backend
- `config.py`: `load_config(env)` with production safety checks (SECRET_KEY, CORS `*`, token expiry).
- `database.py`: adds and backfills `options.stable_id` on existing databases.
- `models.py`: `Option.stable_id`.
- `versioning.py`: stable ids in snapshots, `normalize_snapshot` for legacy snapshots, `virtual_baseline`, `InvalidSnapshot`.
- `repositories.py`: paged version list and count.
- `schemas.py`: optional `RestoreIn` (`expected_version`).
- `services.py`: version-number races return 409.
- `version_service.py`: read-only GETs, pagination, safe atomic restore matching options by `stable_id`.
- `routers/versions.py`: `limit`/`offset`, `X-Total-Count`, optional restore body.
- `main.py`: CORS exposes `X-Total-Count`.
- `.env.example`: new.
- Tests: `test_hardening.py`, `test_config_safety.py` (new); v2 tests unchanged.

## Frontend
- `api.js`: `listVersionsPage`, `expectedVersion` on restore, `isConflict`.
- `diff.js`: stable-id option matching with `key` fallback, `restoreWarnings`.
- `RestoreDialog.jsx`, `VersionHistoryPage.jsx`, `VersionViewerPage.jsx`: warnings, paging, `expected_version`, conflict banner.
- `styles.css`: pager and warning-list styles.

## Compatibility
All endpoint paths, status codes and response shapes are preserved; new behaviour is additive. BR-1 to BR-42 unchanged. No new dependencies.
