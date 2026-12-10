# Bookmark Manager

Save website links, organize them into folders, add tags, search, and mark favorites.
FastAPI + SQLite backend that also serves a vanilla JS frontend. Single user, local only.

## Run

```bash
cd code
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. Data is stored in `code/bookmarks.db` (override with the `BOOKMARKS_DB` env var).

## Test

```bash
cd code
python -m pytest -q
```

## API

| Method and path | Purpose |
|---|---|
| GET /api/bookmarks?q=&folder_id=&unfiled=&tag=&favorite= | List, newest first; filters combine with AND |
| POST /api/bookmarks | Create (response has `duplicate`) |
| GET, PUT, DELETE /api/bookmarks/{id} | Read, edit, delete |
| PUT /api/bookmarks/{id}/favorite | Body `{"favorite": true}` |
| GET, POST /api/folders | List with counts, create |
| PUT, DELETE /api/folders/{id} | Rename, delete (bookmarks become unfiled) |
| GET /api/tags | Tags with usage counts |

Errors return `{"detail": "...", "field": "..."}` with 404, 409 or 422.
