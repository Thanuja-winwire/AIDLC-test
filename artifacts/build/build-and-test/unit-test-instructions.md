# Unit Test Execution

The test suite is pytest-based API tests (FastAPI `TestClient`) over a temporary SQLite database, covering bookmarks, folders, tags and search (US-1 to US-8).

## Run
```bash
cd code
python -m pytest -q --cov=app --cov-report=term-missing --junitxml=test-results.xml
```
(If `pytest-cov` is not installed, run `python -m pytest -q`.)

## Review results
- **Expected**: all tests pass, 0 failures, 0 errors.
- **Coverage target**: 80%+ on `app/` (services and repositories).
- **Report**: `code/test-results.xml` (JUnit) and terminal coverage output.

## If tests fail
1. Read the failing assertion in the pytest output.
2. Fix the code (or test) in `code/`.
3. Re-run until green.

Note: a passing test run does not replace the compile check (`python -m compileall -q app tests`) or the real-process flow in the build instructions.
