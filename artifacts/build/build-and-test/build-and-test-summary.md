# Build and Test Summary

| Item | Detail |
|---|---|
| Units | 1 (decision-journal): FastAPI backend + React/Vite frontend |
| Backend build | `pip install -r requirements.txt`, `python -m compileall app tests` |
| Frontend build | `npm install`, `npm run build` |
| Tests | `pytest` in `code/backend` (scoring + API) |
| Run together | backend :8000, frontend :5173 with `/api` proxy |
| Integration | register/login, then decision, option, pro/con, finalize, outcome |

Nothing was executed in the Build phase. Verify runs the build, tests and integration flow.
