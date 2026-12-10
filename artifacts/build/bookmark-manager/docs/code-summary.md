# Code Summary: bookmark-manager

Stories: US-1 to US-8. Greenfield Python, all code under `code/`.

## Structure
- `app/db.py`, `errors.py`, `schemas.py`: SQLite schema and per-request connection, error types, request models.
- `app/repositories/`: parameterized SQL (bookmarks with escaped LIKE search, folders, tags).
- `app/services/`: validation, tag normalization (max 10, 30 chars, lowercase), duplicate warning, folder uniqueness.
- `app/routers/` and `main.py`: REST API under `/api`, JSON error handlers, static frontend at `/`.
- `app/static/`: `index.html`, `styles.css` (design tokens, sidebar and card layout), `js/` modules (`api`, `store`, `components`, `app`) with `data-testid` attributes. User text is rendered with `textContent`.
- `tests/`: pytest API tests for bookmarks, folders, tags and search.

## Static checks done (reading the code)
- Imports resolve to existing files; the only third-party packages (fastapi, uvicorn, pytest, httpx) are in `requirements.txt`.
- Every frontend call path matches a registered route literally, including `PUT /api/bookmarks/{id}/favorite`.
- Defaults connect: the server binds 127.0.0.1:8000 and the frontend uses same-origin relative paths, so no proxy is needed.

## Not run here
Install, tests, boot and the browser self-check are run in Build and Test instructions and Verify. No screenshot was captured in this phase, so the visual baseline has not been confirmed by rendering.
