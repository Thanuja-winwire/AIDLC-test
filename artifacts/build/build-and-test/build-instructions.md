# Build Instructions

## Prerequisites
Python 3.11+, Node 18+, npm.

## Backend (`code/backend`)
1. `python -m venv .venv && source .venv/bin/activate`
2. `pip install -r requirements.txt`
3. Compile check: `python -m compileall app tests`
4. Start: `uvicorn app.main:app --port 8000` (creates `decision_journal.db` on first boot)

## Frontend (`code/frontend`)
1. `npm install`
2. Build check: `npm run build` (must exit 0)
3. Dev server: `npm run dev` (port 5173; `/api` proxied to `http://localhost:8000`)

## Start both together
Start the backend first, then the frontend. Confirm connection: `curl http://localhost:5173/api/health` returns `{"status":"ok"}` (goes through the Vite proxy).

## Environment (optional)
`SECRET_KEY`, `DATABASE_URL`, `TOKEN_EXPIRE_MINUTES`, `CORS_ORIGINS`.
