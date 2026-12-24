# Decision Journal

Record important decisions, compare options with weighted pros and cons, save a final decision, review the outcome later, and keep a full, hardened version history of every significant change.

## Run locally

Backend (port 8000):
```
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Frontend (port 5173, proxies `/api` to 8000):
```
cd frontend
npm install
npm run dev
```
Open http://localhost:5173, register, and start recording decisions.

## Tests
```
cd backend && pytest
```
The v2 tests (`test_versioning.py` and the earlier ones) are unchanged. v3 adds `test_hardening.py` and `test_config_safety.py`.

## Configuration
`APP_ENV`, `SECRET_KEY`, `DATABASE_URL` (default SQLite file), `TOKEN_EXPIRE_MINUTES`, `CORS_ORIGINS`. See `backend/.env.example`.

Production safety: with `APP_ENV=production` the app refuses to start if `SECRET_KEY` is missing, is the development default or is shorter than 32 characters, or if `CORS_ORIGINS` contains `*`. `TOKEN_EXPIRE_MINUTES` must be a positive integer. Development defaults are unchanged.

## How it works
- Score = sum of pro weights − sum of con weights (weights 1–5); ties share a rank.
- Saving a final decision locks options and pros/cons. Recording an outcome later makes it "Reviewed".

## Versioning
- Each significant change saves a new immutable version, a full JSON snapshot of the decision, in the same transaction as the change.
- Significant changes: title or description edits, adding or removing an option, saving or changing the final decision, creating or editing the outcome, and restoring a version.
- Not versioned: pro/con edits, option renames or notes edits, and saves that change nothing.
- Existing decisions without versions get "Initial version (migrated)" as version 1 on their first write. Reading never writes: the GET endpoints return an in-memory baseline.
- Deleting a decision permanently deletes its version history.

### v3 hardening
- **Stable option identity:** every option has a permanent `stable_id`. Snapshots store it, and diff and restore match options by it. `init_db` adds and backfills the column on existing databases.
- **Safe restore:** the snapshot is validated first (damaged snapshot: 409, nothing changed). A restore never takes an option id from a snapshot, so it cannot claim another decision's option. It is one transaction and fully applies or changes nothing.
- **Concurrency:** a lost race on the version number returns 409 "This decision was changed by another request. Reload and try again." Restore accepts an optional body `{"expected_version": n}` and returns 409 if the current version differs.
- **Pagination:** the version list accepts optional `limit` (1–100) and `offset`. The body stays a plain list, newest first, and the `X-Total-Count` header carries the total.
- **Legacy snapshots:** v2 snapshots are normalized on read (defaults filled; options without `stable_id` get `legacy-{key}`), so they display and diff correctly.

### Version endpoints (under `/api`)
- `GET /decisions/{id}/versions?limit=&offset=` – list versions, newest first
- `GET /decisions/{id}/versions/{n}` – one version with its full snapshot
- `POST /decisions/{id}/versions/{n}/restore` – restore as a new version (optional body `{"expected_version": n}`)

### Frontend routes
- `#/decisions/{id}/versions` – history, with "Load more" paging
- `#/decisions/{id}/versions/{n}` – read-only viewer
- `#/decisions/{id}/compare/{a}/{b}` – side-by-side compare, matching options by stable identity

The restore dialog lists concrete warnings before restoring, and a 409 shows a conflict banner with a Reload action.
