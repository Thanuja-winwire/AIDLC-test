# Code Generation Plan: bookmark-manager

Single unit. Greenfield Python. Code under `code/`; docs under `artifacts/build/bookmark-manager/docs/`.
Inputs: app-architecture.md, business-logic-model.md, business-rules.md, domain-entities.md, frontend-components.md, stories.md.

## Unit Context
- Stories: US-1..US-8 (all). No dependencies on other units.
- Stack: FastAPI, plain sqlite3, pytest + httpx TestClient; vanilla JS ES modules frontend served as static files.
- API (frontend and backend must match literally):
  - `GET/POST /api/bookmarks`, `GET/PUT/DELETE /api/bookmarks/{id}`, `PUT /api/bookmarks/{id}/favorite`
  - `GET/POST /api/folders`, `PUT/DELETE /api/folders/{id}`
  - `GET /api/tags`
  - `GET /` and `/static/*` serve the frontend. Default port 8000, bound to 127.0.0.1.
- Entities: Bookmark, Folder, Tag, BookmarkTag (SQLite).

## Steps
- [x] **Step 1 - Foundation**: requirements.txt, .gitignore, db.py (schema and connection), errors.py, schemas.py (Pydantic models), the three repositories.
- [x] **Step 2 - Business logic and API**: the three services, the three routers, main.py, and pytest API tests.
- [x] **Step 3 - Frontend**: index.html, styles.css, JS modules (api, store, components, app). Uses `data-testid` attributes. No Figma links exist.
- [x] **Step 4 - Documentation**: README.md, unit summary doc, and the file-story map.

## Story Checklist
- [x] US-1 [x] US-2 [x] US-3 [x] US-4 [x] US-5 [x] US-6 [x] US-7 [x] US-8

## File to User Story Map
See `artifacts/build/bookmark-manager/code/file-story-map.md` (approved). All 31 files listed there were generated under `code/`.
