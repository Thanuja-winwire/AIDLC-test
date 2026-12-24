# Test Results Summary

Pipeline run 51521727234 (GitHub Actions): **succeeded**.

| Suite | Tests | Passed | Failed | Skipped |
|---|---|---|---|---|
| Backend pytest (tests.test_api: 6, tests.test_scoring: 5) | 11 | 11 | 0 | 0 |
| Frontend | no test suite | n/a | n/a | n/a |

- Backend compile (`python -m compileall`) passed.
- Frontend `npm run build` passed.
- Not run: any separate server boot or manual integration flow. The pytest API tests cover register, create decision, finalize and outcome through the API.
- Machine-readable results: `test-results.xml` was read from the branch.
