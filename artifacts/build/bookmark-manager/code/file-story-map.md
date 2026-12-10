# File to User Story Map: bookmark-manager

The authoritative map is in `artifacts/build/plans/bookmark-manager-code-generation-plan.md` (31 files under `code/`). Summary by group:

| Group | Files | Stories |
|---|---|---|
| Config | requirements.txt, .gitignore | US-1..US-8 |
| Data layer | app/db.py, app/errors.py, app/schemas.py, app/repositories/* (4) | US-1..US-8 |
| Services | app/services/* (4) | US-1..US-8 |
| API | app/routers/* (4), app/main.py | US-1..US-8 |
| Frontend | app/static/index.html, styles.css, js/api.js, store.js, components.js, app.js | US-1..US-8 |
| Tests | tests/__init__.py, conftest.py, 3 test modules | US-1..US-8 |
| Docs | README.md | US-1 |
