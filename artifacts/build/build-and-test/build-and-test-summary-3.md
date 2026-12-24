# Build and Test Summary (version 3)

- Code: `code/v3/` (v1 and v2 untouched). No new dependencies.
- Build: backend `python -m compileall app tests`; frontend `npm run build`.
- Tests: `pytest --cov=app -v` in `code/v3/backend` (v2 tests unchanged, plus `test_hardening.py` and `test_config_safety.py`).
- Run together: backend on 8000, frontend on 5173; check `/api/health` through the proxy.
- Integration and browser checks are described in the integration instructions; they are run by Verify, not here.
- Nothing has been executed in the Build phase.
