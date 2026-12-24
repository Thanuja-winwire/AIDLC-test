# Code Summary (Version 2): decision-journal

Built in `code/v2/` on top of the version 1 copy. Adds versioning (US-10 to US-14); US-2 delete text updated.

## Backend
- `models.py`: `DecisionVersion` (append-only JSON snapshot); cascade delete from `Decision`.
- `versioning.py`: snapshots, significant-change detection, record without commit, migration baseline.
- `repositories.py`: version queries (max number, list, get by number).
- `services.py`: decision, option, finalize and outcome services record a version and commit once.
- `version_service.py`: list, get, restore (new version, history untouched, 409 on current).
- `routers/versions.py`, `main.py`: three new endpoints.
- `tests/test_versioning.py`: versioning, restore, migration, ownership, delete cascade.

## Frontend
- `api.js`, `App.jsx`: version calls and routes.
- `diff.js`: client-side snapshot diff.
- Pages: history, viewer, diff. Components: list, viewer, diff view, restore dialog.
- `DecisionEditorPage.jsx`, `ConfirmDialog.jsx`, `styles.css`: history link, delete text, explicit button types, new styles.

## Not yet verified
Nothing has been built, run or rendered; Verify will do that.
