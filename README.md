# LMS — Course catalog, search and lessons

FastAPI backend (`backend/`) and React + Vite frontend (`frontend/`).
Covers the course catalog and search, and lessons and learning materials (US-4).

## Setup

Prerequisites: Python 3.11+, Node.js 18+.

Backend:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Environment variables (in `backend/.env`):

| Variable | Example |
|---|---|
| `DATABASE_URL` | `sqlite:///./lms.db` |
| `SECRET_KEY` | `change-me-in-production` |
| `STORAGE_DIR` | `./storage` |
| `MAX_UPLOAD_BYTES` | `10485760` |

Frontend:

```bash
cd frontend
npm install
```

## Run

Start the backend (http://localhost:8000):

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

Start the frontend (http://localhost:5173, proxies `/api` to port 8000):

```bash
cd frontend
npm run dev
```

Open http://localhost:5173 to browse and search the course catalog.
Instructors manage lessons at `/instructor/courses/:courseId`.
Uploads are limited to 10 MB and to an allow-list of document, image and archive types.

## Test

Backend:

```bash
cd backend
pytest
```

Frontend:

```bash
cd frontend
npm test
```
