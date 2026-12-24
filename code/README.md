# Decision Journal

Record important decisions, compare options with weighted pros and cons, save a final decision, and review the outcome later.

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
