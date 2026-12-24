# Unit Test Instructions

Run from `code/backend`: `pytest -v`

- `tests/test_scoring.py`: score formula, negative scores, empty option, competition ranking with ties.
- `tests/test_api.py`: registration/login rules, validation (blank title, weight 6), scoring and ties through the API, finalizing a non-top option, locking after Decided, outcome create/edit and Reviewed status, status filter and search, newest-first order, owner isolation, delete.

Expected: all tests pass. The frontend has no unit tests (Simple scope); it is covered by the build check and the integration flow.
