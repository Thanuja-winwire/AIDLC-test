# Code Summary: decision-journal

**Backend** (`code/backend`): FastAPI + SQLAlchemy + SQLite, JWT auth (scrypt hashing). Layers: routers → services → repositories → models. Scoring is derived on read (`scoring.py`). Rules BR-1..26 enforced in schemas (validation) and services (state/locking/ownership).

**Frontend** (`code/frontend`): React 18 + Vite, custom design-system stylesheet, hash routing. Pages: Auth, Decision list, Decision editor. Components: OptionCard, ComparePanel, FinalizeDialog, OutcomeForm, StatusBadge, ConfirmDialog. Designed empty, loading and error states; `data-testid` attributes throughout.

**Wiring**: backend :8000, Vite :5173 proxying `/api`. Frontend paths match registered routes: `/api/auth/*`, `/api/decisions[/{id}]`, `/api/decisions/{id}/options`, `/api/options/{id}[/items]`, `/api/items/{id}`, `/api/decisions/{id}/finalize`, `PUT /api/decisions/{id}/outcome`.

**Tests**: `tests/test_scoring.py`, `tests/test_api.py` (auth, validation, ties, locking, finalize, outcome, filters, ownership). Not executed in this phase; Verify runs them.

All 38 planned files created.
