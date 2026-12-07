# LMS

FastAPI backend (`backend/`) and React + Vite frontend (`frontend/`).
This slice covers lessons and learning materials (US-4).

## Setup

Backend:

```
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Frontend:

```
cd frontend
npm install
```

## Run

```
cd backend && uvicorn app.main:app --reload --port 8000
cd frontend && npm run dev
```

The frontend runs on http://localhost:5173 and proxies `/api` to the backend on port 8000.
Uploads are limited to 10 MB and to an allow-list of document, image and archive types.

## Test

```
cd backend && pytest
cd frontend && npm test
```
