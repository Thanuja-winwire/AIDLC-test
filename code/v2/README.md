# Decision Journal

Record important decisions, compare options with weighted pros and cons, save a final decision, review the outcome later, and keep a full version history of every significant change.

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

## Configuration (optional env vars)
`SECRET_KEY`, `DATABASE_URL` (default SQLite file), `TOKEN_EXPIRE_MINUTES`, `CORS_ORIGINS`.

## How it works
- Score = sum of pro weights − sum of con weights (weights 1–5); ties share a rank.
- Saving a final decision locks options and pros/cons. Recording an outcome later makes it "Reviewed".

## Versioning
- Each significant change saves a new immutable version, a full JSON snapshot of the decision, in the same transaction as the change.
- Significant changes: title or description edits, adding or removing an option, saving or changing the final decision, creating or editing the outcome, and restoring a version.
- Not versioned: pro/con edits, option renames or notes edits, and saves that change nothing.
- Each version records its number, time, author and a change summary.
- Existing decisions without versions get "Initial version (migrated)" as version 1 before their first change.
- Restore copies an old version's content back (options, pros/cons, outcome) and creates a new "Restored from version N" version. History is never edited or deleted. Restoring the current version is not allowed (409).
- Deleting a decision permanently deletes its version history.
- Compare runs in the frontend by diffing two snapshots.

### Version endpoints (under `/api`)
- `GET /decisions/{id}/versions` – list versions, newest first
- `GET /decisions/{id}/versions/{n}` – one version with its full snapshot
- `POST /decisions/{id}/versions/{n}/restore` – restore as a new version

### Frontend routes
- `#/decisions/{id}/versions` – history
- `#/decisions/{id}/versions/{n}` – read-only viewer
- `#/decisions/{id}/compare/{a}/{b}` – side-by-side compare
