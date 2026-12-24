# Build and Test Summary (version 2)

| Item | Detail |
|---|---|
| Units | 1 (decision-journal): FastAPI backend + React/Vite frontend, code in `code/v2/` |
| Backend build | `pip install -r requirements.txt`, `python -m compileall app tests` |
| Frontend build | `npm install`, `npm run build` |
| Tests | `pytest` in `code/v2/backend` (scoring, API, versioning) |
| Run together | backend :8000, frontend :5173 with `/api` proxy |
| Integration | login, then versions list/get/restore, migration baseline, delete cascade |

Nothing was executed in the Build phase. Verify runs the build, tests and integration flow.
