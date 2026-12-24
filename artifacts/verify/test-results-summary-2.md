# Test Results Summary - Version 2

Run: https://github.com/Thanuja-winwire/AIDLC-test/actions/runs/51554961781 (result: succeeded)
Code under test: `code/v2/`

| Suite | Tests | Passed | Failed | Skipped |
|---|---|---|---|---|
| tests.test_api | 6 | 6 | 0 | 0 |
| tests.test_scoring | 5 | 5 | 0 | 0 |
| tests.test_versioning (new) | 6 | 6 | 0 | 0 |
| **Total** | **17** | **17** | **0** | **0** |

## Other gates
- Backend compile gate (`compileall app tests`): passed.
- Frontend `npm install` and `npm run build`: passed. This confirms the new history, viewer, diff and restore pages, and the earlier import warnings, resolve.

## Not run
- Frontend unit tests: none exist in the project.
- Live integration and browser checks from the integration instructions (login, then version list/get/restore against a running server, and the UI walkthrough): the CI pipeline does not run them. They are **not run**, not passing.
- Performance tests: optional, not run.
