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
- [ ] **Step 1 - Foundation**: requirements.txt, .gitignore, db.py (schema and connection), errors.py, schemas.py (Pydantic models), the three repositories.
- [ ] **Step 2 - Business logic and API**: the three services (validation, tag normalization, duplicate warning, unfile on folder delete), the three routers, main.py (error handlers, static mount), and pytest API tests.
- [ ] **Step 3 - Frontend**: index.html, styles.css (design tokens, sidebar and card layout, SVG icons, all states), JS modules (api, store, components, app). Uses `data-testid` attributes. Enterprise UI Baseline applies. No Figma links exist.
- [ ] **Step 4 - Documentation**: README.md, unit summary doc, and the file-story map.

## Story Checklist
- [ ] US-1 [ ] US-2 [ ] US-3 [ ] US-4 [ ] US-5 [ ] US-6 [ ] US-7 [ ] US-8

## File to User Story Map

| File path | User stories |
|-----------|--------------|
| code/requirements.txt | US-1: Save a bookmark (FR-1); US-2: Edit and delete bookmarks (FR-2, FR-3); US-3: Manage folders (FR-4, FR-6); US-4: File bookmarks into folders (FR-5, FR-7); US-5: Tag bookmarks (FR-8); US-6: Browse by tag (FR-9); US-7: Mark favorites (FR-10); US-8: Search and combine filters (FR-11, FR-12) |
| code/.gitignore | US-1: Save a bookmark (FR-1) |
| code/app/__init__.py | US-1: Save a bookmark (FR-1) |
| code/app/db.py | US-1: Save a bookmark (FR-1); US-3: Manage folders (FR-4, FR-6); US-5: Tag bookmarks (FR-8) |
| code/app/errors.py | US-1: Save a bookmark (FR-1); US-3: Manage folders (FR-4, FR-6) |
| code/app/schemas.py | US-1: Save a bookmark (FR-1); US-2: Edit and delete bookmarks (FR-2, FR-3); US-3: Manage folders (FR-4, FR-6); US-5: Tag bookmarks (FR-8); US-7: Mark favorites (FR-10) |
| code/app/repositories/__init__.py | US-1: Save a bookmark (FR-1) |
| code/app/repositories/bookmark_repo.py | US-1: Save a bookmark (FR-1); US-2: Edit and delete bookmarks (FR-2, FR-3); US-4: File bookmarks into folders (FR-5, FR-7); US-7: Mark favorites (FR-10); US-8: Search and combine filters (FR-11, FR-12) |
| code/app/repositories/folder_repo.py | US-3: Manage folders (FR-4, FR-6); US-4: File bookmarks into folders (FR-5, FR-7) |
| code/app/repositories/tag_repo.py | US-5: Tag bookmarks (FR-8); US-6: Browse by tag (FR-9) |
| code/app/services/__init__.py | US-1: Save a bookmark (FR-1) |
| code/app/services/bookmark_service.py | US-1: Save a bookmark (FR-1); US-2: Edit and delete bookmarks (FR-2, FR-3); US-5: Tag bookmarks (FR-8); US-7: Mark favorites (FR-10); US-8: Search and combine filters (FR-11, FR-12) |
| code/app/services/folder_service.py | US-3: Manage folders (FR-4, FR-6); US-4: File bookmarks into folders (FR-5, FR-7) |
| code/app/services/tag_service.py | US-5: Tag bookmarks (FR-8); US-6: Browse by tag (FR-9) |
| code/app/routers/__init__.py | US-1: Save a bookmark (FR-1) |
| code/app/routers/bookmarks.py | US-1: Save a bookmark (FR-1); US-2: Edit and delete bookmarks (FR-2, FR-3); US-4: File bookmarks into folders (FR-5, FR-7); US-7: Mark favorites (FR-10); US-8: Search and combine filters (FR-11, FR-12) |
| code/app/routers/folders.py | US-3: Manage folders (FR-4, FR-6); US-4: File bookmarks into folders (FR-5, FR-7) |
| code/app/routers/tags.py | US-5: Tag bookmarks (FR-8); US-6: Browse by tag (FR-9) |
| code/app/main.py | US-1: Save a bookmark (FR-1); US-2: Edit and delete bookmarks (FR-2, FR-3); US-3: Manage folders (FR-4, FR-6) |
| code/app/static/index.html | US-1: Save a bookmark (FR-1); US-2: Edit and delete bookmarks (FR-2, FR-3); US-3: Manage folders (FR-4, FR-6); US-4: File bookmarks into folders (FR-5, FR-7); US-5: Tag bookmarks (FR-8); US-6: Browse by tag (FR-9); US-7: Mark favorites (FR-10); US-8: Search and combine filters (FR-11, FR-12) |
| code/app/static/styles.css | US-1: Save a bookmark (FR-1); US-2: Edit and delete bookmarks (FR-2, FR-3); US-3: Manage folders (FR-4, FR-6); US-4: File bookmarks into folders (FR-5, FR-7); US-5: Tag bookmarks (FR-8); US-6: Browse by tag (FR-9); US-7: Mark favorites (FR-10); US-8: Search and combine filters (FR-11, FR-12) |
| code/app/static/js/api.js | US-1: Save a bookmark (FR-1); US-2: Edit and delete bookmarks (FR-2, FR-3); US-3: Manage folders (FR-4, FR-6); US-6: Browse by tag (FR-9); US-7: Mark favorites (FR-10) |
| code/app/static/js/store.js | US-4: File bookmarks into folders (FR-5, FR-7); US-6: Browse by tag (FR-9); US-7: Mark favorites (FR-10); US-8: Search and combine filters (FR-11, FR-12) |
| code/app/static/js/components.js | US-1: Save a bookmark (FR-1); US-2: Edit and delete bookmarks (FR-2, FR-3); US-3: Manage folders (FR-4, FR-6); US-5: Tag bookmarks (FR-8); US-7: Mark favorites (FR-10) |
| code/app/static/js/app.js | US-1: Save a bookmark (FR-1); US-2: Edit and delete bookmarks (FR-2, FR-3); US-3: Manage folders (FR-4, FR-6); US-4: File bookmarks into folders (FR-5, FR-7); US-5: Tag bookmarks (FR-8); US-6: Browse by tag (FR-9); US-7: Mark favorites (FR-10); US-8: Search and combine filters (FR-11, FR-12) |
| code/tests/__init__.py | US-1: Save a bookmark (FR-1) |
| code/tests/conftest.py | US-1: Save a bookmark (FR-1); US-3: Manage folders (FR-4, FR-6) |
| code/tests/test_bookmarks_api.py | US-1: Save a bookmark (FR-1); US-2: Edit and delete bookmarks (FR-2, FR-3); US-7: Mark favorites (FR-10) |
| code/tests/test_folders_api.py | US-3: Manage folders (FR-4, FR-6); US-4: File bookmarks into folders (FR-5, FR-7) |
| code/tests/test_tags_search_api.py | US-5: Tag bookmarks (FR-8); US-6: Browse by tag (FR-9); US-8: Search and combine filters (FR-11, FR-12) |
| code/README.md | US-1: Save a bookmark (FR-1) |
