# Build Instructions (version 2)

Version 2 code lives in `code/v2/` (copy of version 1 plus versioning). No new dependencies were added.

## Prerequisites
Python 3.11+, Node 18+, npm.

## Backend (`code/v2/backend`)
1. `python -m venv .venv && source .venv/bin/activate`
2. `pip install -r requirements.txt`
3. Compile check: `python -m compileall app tests`
4. Start: `uvicorn app.main:app --port 8000`. The new `decision_versions` table is created on first boot. Existing decisions get a baseline version 1 ("Initial version (migrated)") lazily, on first read of their history or first change.

## Frontend (`code/v2/frontend`)
1. `npm install`
2. Build check: `npm run build` (must exit 0)
3. Dev server: `npm run dev` (port 5173; `/api` proxied to `http://localhost:8000`)

## Start both together
Start the backend first, then the frontend. Confirm connection: `curl http://localhost:5173/api/health` returns `{"status":"ok"}`.

## Environment (optional)
`SECRET_KEY`, `DATABASE_URL`, `TOKEN_EXPIRE_MINUTES`, `CORS_ORIGINS`.

## Troubleshooting
- Import errors for `app.versioning` or `app.version_service`: run from `code/v2/backend`, not `code/backend`.
- Old `decision_journal.db` from version 1: it works as is; the versions table is added automatically.
