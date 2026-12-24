# Code Generation Plan (Version 3): decision-journal (single unit)

Version 3 is a hardening pass on the version 2 versioning feature. It starts in Build; Inception and Design are unchanged and their version 2 documents still apply (`stories-2.md`, `business-rules-2.md` BR-1 to BR-42, `components-2.md`). Code goes in `code/v3/`, a copy of `code/v2/`. `code/v1/`-flat and `code/v2/` are never modified. Only the files in the map are changed or added. The v2 tests are copied and left untouched, and they must pass unchanged.

## Compatibility rules (non-negotiable)
- Every existing endpoint keeps its path, method, status codes and response shape. New behaviour is additive only: optional query parameters, an optional request body, extra response headers, and extra fields inside version snapshots.
- Business rules BR-1 to BR-42 are unchanged.
- No new dependency.

## Design of each hardening item
1. **Stable option identity.** `Option` gets a `stable_id` (UUID string), assigned on creation and never changed. Snapshots gain `options[].stable_id` next to the existing `key` (the option id at snapshot time). `init_db` adds the column to an existing database and backfills it. Diff and restore match options by `stable_id`, so an option keeps its identity across a restore, even though the restore may give it a new row id.
2. **Safe restore.** The snapshot is normalized and validated before anything is changed. A malformed snapshot is rejected with 409 and nothing is modified. Options are matched by `stable_id` and are never created with a row id taken from a snapshot, so an id owned by another decision can't be claimed. The final option is resolved through `stable_id`. Everything runs in one transaction and rolls back on any error, so a restore either fully applies with its new version or changes nothing.
3. **Concurrency handling.** The unique `(decision_id, version_number)` constraint is the guard. A violation on commit, which means two writers raced, is rolled back and returned as 409 "This decision was changed by another request. Reload and try again." Restore also accepts an optional body `{"expected_version": n}`. If the current version differs, it returns 409 with the same message and changes nothing. Omitting the body works as in v2.
4. **Read-only GET endpoints.** The two GET version endpoints no longer write. A decision with no stored versions gets a virtual "Initial version (migrated)" version 1 built in memory and returned, not saved. The baseline is stored on the first write (as in v2) or on restore.
5. **Pagination.** `GET /decisions/{id}/versions` accepts optional `limit` (1 to 100) and `offset` (0 or more). The body is still a plain list, newest first. Without parameters it returns everything, as in v2. A new `X-Total-Count` header is always sent and is exposed through CORS. `is_current` is always computed against the real latest version.
6. **Legacy snapshot compatibility.** A `normalize_snapshot` function accepts v2 snapshots, and snapshots with missing optional fields, and fills defaults. A v2 option with no `stable_id` gets `legacy-{key}`. Responses return normalized snapshots, so old and new versions render and diff correctly.
7. **Production configuration safety.** `config.py` gets a testable `load_config(env)`. With `APP_ENV=production` it refuses to start (clear error) if `SECRET_KEY` is missing, is the dev default or is shorter than 32 characters, or if `CORS_ORIGINS` contains `*`. `TOKEN_EXPIRE_MINUTES` is parsed safely and must be positive. CORS origins are trimmed and empty entries dropped. Development defaults are unchanged. `.env.example` documents it.
8. **Frontend.** The diff matches options by `stable_id`, falling back to `key` for legacy snapshots. The restore dialog shows concrete warnings (options replaced, outcome dropped, status changing from Decided to Draft, and the other changes this restore will make). The history page is paginated with "Load more" and a total count. Restore sends `expected_version`, and a 409 shows a conflict banner with a "Reload" action. The API client reads `X-Total-Count`.

## Steps
- [ ] **Step 1 – Backend foundation**: `config.py` (production safety), `database.py` (column add and backfill), `models.py` (`stable_id`), `versioning.py` (stable ids, `normalize_snapshot`, virtual baseline), `repositories.py` (paged query and count).
- [ ] **Step 2 – Backend services, API and tests**: `schemas.py`, `services.py` (conflict handling), `version_service.py` (read-only GETs, safe restore, pagination), `routers/versions.py`, `main.py` (CORS header exposure, conflict handler), `.env.example`, `tests/test_hardening.py`, `tests/test_config_safety.py`.
- [ ] **Step 3 – Frontend**: `api.js`, `diff.js`, history and viewer pages, `RestoreDialog.jsx`, `styles.css`.
- [ ] **Step 4 – Documentation**: README for v3 and the unit summary `build/decision-journal/docs/code-summary-3.md`.

## File to User Story Map
See the table in `build/decision-journal/code/file-story-map-3.md` (20 files: 13 backend, 6 frontend, 1 README). The planned file count equals the row count.

| File path | User stories |
|-----------|--------------|
| code/v3/backend/app/config.py | US-1 Accounts (FR-1) |
| code/v3/backend/app/database.py | US-10 Automatic versioning (FR-10, FR-13, FR-17) |
| code/v3/backend/app/models.py | US-3 Options (FR-3); US-10 Automatic versioning (FR-10, FR-13, FR-17); US-13 Restore a version (FR-15) |
| code/v3/backend/app/versioning.py | US-10 Automatic versioning (FR-10, FR-13, FR-17); US-11 Version history and attribution (FR-11, FR-14); US-12 Compare versions (FR-12) |
| code/v3/backend/app/repositories.py | US-11 Version history and attribution (FR-11, FR-14) |
| code/v3/backend/app/schemas.py | US-13 Restore a version (FR-15) |
| code/v3/backend/app/services.py | US-3 Options (FR-3); US-7 Save final decision (FR-7); US-8 Review outcomes (FR-8); US-10 Automatic versioning (FR-10, FR-13, FR-17) |
| code/v3/backend/app/version_service.py | US-11 Version history and attribution (FR-11, FR-14); US-12 Compare versions (FR-12); US-13 Restore a version (FR-15) |
| code/v3/backend/app/routers/versions.py | US-11 Version history and attribution (FR-11, FR-14); US-13 Restore a version (FR-15) |
| code/v3/backend/app/main.py | US-10 Automatic versioning (FR-10, FR-13, FR-17); US-11 Version history and attribution (FR-11, FR-14) |
| code/v3/backend/.env.example | US-1 Accounts (FR-1) |
| code/v3/backend/tests/test_hardening.py | US-10 Automatic versioning (FR-10, FR-13, FR-17); US-11 Version history and attribution (FR-11, FR-14); US-12 Compare versions (FR-12); US-13 Restore a version (FR-15) |
| code/v3/backend/tests/test_config_safety.py | US-1 Accounts (FR-1) |
| code/v3/frontend/src/api.js | US-11 Version history and attribution (FR-11, FR-14); US-13 Restore a version (FR-15) |
| code/v3/frontend/src/diff.js | US-12 Compare versions (FR-12) |
| code/v3/frontend/src/pages/VersionHistoryPage.jsx | US-11 Version history and attribution (FR-11, FR-14); US-13 Restore a version (FR-15) |
| code/v3/frontend/src/pages/VersionViewerPage.jsx | US-11 Version history and attribution (FR-11, FR-14); US-13 Restore a version (FR-15) |
| code/v3/frontend/src/components/RestoreDialog.jsx | US-13 Restore a version (FR-15) |
| code/v3/frontend/src/styles.css | US-11 Version history and attribution (FR-11, FR-14); US-13 Restore a version (FR-15) |
| code/v3/README.md | US-10 Automatic versioning (FR-10, FR-13, FR-17); US-11 Version history and attribution (FR-11, FR-14); US-12 Compare versions (FR-12); US-13 Restore a version (FR-15) |
- [x] Step 3 – Frontend (api.js, diff.js, VersionHistoryPage.jsx, VersionViewerPage.jsx, RestoreDialog.jsx, styles.css) written.
- [x] Steps 1, 2 and 4 written (backend foundation; services, API and tests; README and unit summary). Step 3 was ticked earlier.
