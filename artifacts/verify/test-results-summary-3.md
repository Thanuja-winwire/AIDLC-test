# Test Results Summary — Version 3 (`code/v3/`)

Pipeline: GitHub Actions run 51572420338 — **succeeded**.

| Suite | Tests | Passed | Failed | Skipped |
|---|---|---|---|---|
| tests.test_api (v2, unchanged) | 6 | 6 | 0 | 0 |
| tests.test_scoring (v2, unchanged) | 5 | 5 | 0 | 0 |
| tests.test_versioning (v2, unchanged) | 6 | 6 | 0 | 0 |
| tests.test_config_safety (new) | 6 | 6 | 0 | 0 |
| tests.test_hardening (new) | 10 | 10 | 0 | 0 |
| **Total** | **33** | **33** | **0** | **0** |

- Backend compile check and frontend `npm run build` steps completed as part of the successful run.
- All v2 tests passed unchanged.
- Machine-readable results: `test-results-3.xml` (committed by the pipeline).

## Not run
- Frontend unit tests: none exist. The new stable-id diff, restore warnings, pagination and conflict banner are only compile-checked.
- Integration and browser checks from the build instructions are not run by CI.
- The version-number race test simulates a stale read, not two concurrent requests.
