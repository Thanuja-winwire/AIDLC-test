# Build Instructions (version 3)

Version 3 code lives in `code/v3/` (copy of version 2 plus hardening). `code/v1` and `code/v2` are untouched. No new dependencies.

## Prerequisites
Python 3.11+, Node 18+, npm.

## Backend (`code/v3/backend`)
1. `python -m venv .venv && source .venv/bin/activate`
2. `pip install -r requirements.txt`
3. Compile check: `python -m compileall app tests`
4. Start (development): `uvicorn app.main:app --port 8000`. On boot `init_db` adds `options.stable_id` to an existing database and backfills it (safe to repeat).
5. Start (production): set `APP_ENV=production`, a `SECRET_KEY` of at least 32 characters that is not the dev default, and explicit `CORS_ORIGINS` (no `*`). Otherwise startup fails by design. See `.env.example`.

## Frontend (`code/v3/frontend`)
1. `npm install`
2. Build check: `npm run build` (must exit 0)
3. Dev server: `npm run dev` (port 5173; `/api` proxied to `http://localhost:8000`)

## Start both together
Start the backend first, then the frontend. Confirm: `curl http://localhost:5173/api/health` returns `{"status":"ok"}`.

## Environment
`APP_ENV`, `SECRET_KEY`, `DATABASE_URL`, `TOKEN_EXPIRE_MINUTES` (positive integer), `CORS_ORIGINS`.

## Troubleshooting
- Startup error in production: check `SECRET_KEY` length/default and CORS `*`.
- Run from `code/v3/backend`, not another version's folder.
- An existing v1 or v2 `decision_journal.db` works as is.
