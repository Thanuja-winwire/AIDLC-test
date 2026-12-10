# Application Architecture: Bookmark Manager

## Summary
One deployable unit: a FastAPI app serving a JSON REST API under `/api` and the static vanilla JS frontend at `/`. Persistence is SQLite via plain `sqlite3` with parameterized queries. Backend is layered as routers, services, repositories. Bound to 127.0.0.1 by default.

## Decisions (from plan answers)
- Three-layer backend.
- Vanilla HTML/CSS/ES modules frontend, no build step.
- Plain `sqlite3`, `LIKE` search (adequate for ~10k rows, NFR-3).

## Proposed code layout (for Build)
```
code/
  app/
    main.py  db.py  errors.py  schemas.py
    routers/   bookmarks.py folders.py tags.py
    services/  bookmark_service.py folder_service.py tag_service.py
    repositories/ bookmark_repo.py folder_repo.py tag_repo.py
    static/    index.html styles.css js/...
  tests/
  requirements.txt  README.md
```

## Requirement coverage
FR-1..3, 10 -> BookmarkRouter/Service. FR-4..7 -> Folder components. FR-8, 9 -> Tag components. FR-11, 12 -> BookmarkRepository.find. NFR-1 -> App binding. NFR-4 -> parameterized SQL, escaped LIKE, `textContent` rendering. NFR-5 -> StaticFrontend. NFR-6 -> pytest API tests.

## Details
See `components.md`, `component-methods.md`, `services.md`, `component-dependency.md`.
