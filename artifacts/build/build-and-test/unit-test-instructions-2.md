# Unit Test Instructions (version 2)

Run from `code/v2/backend`: `pytest -v`

- `tests/test_scoring.py`: unchanged from version 1.
- `tests/test_api.py`: version 1 API tests (accounts, validation, scoring, finalize, locking, outcome, filters, isolation, delete).
- `tests/test_versioning.py` (new):
  - version 1 on create ("Decision created")
  - title edit creates a version; unchanged save does not
  - pro/con edits create no version
  - finalize and outcome create versions
  - restore creates a "Restored from version N" version, copies options, pros/cons and outcome, and leaves history unchanged
  - restoring the current version returns 409
  - migration baseline "Initial version (migrated)" for decisions with no versions
  - ownership: other users get 404 for versions and restore
  - deleting a decision deletes its versions

Expected: all tests pass. Coverage: `pytest --cov=app`.

The frontend has no test suite; `diff.js` and the pages are covered by `npm run build` and the browser check in the integration instructions.
