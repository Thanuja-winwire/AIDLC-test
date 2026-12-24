# Code Generation Plan: decision-journal (single unit)

## Unit context
- Stories: US-1 to US-9 (all). Dependencies: none (single unit). Inputs: app-architecture.md, business-rules.md (BR-1..26), domain-entities.md, business-logic-model.md, frontend-components.md.
- Stack (no NFR stage ran, so chosen here, Simple scope): Backend Python 3.11 + FastAPI + SQLAlchemy + SQLite, JWT bearer auth, passlib/bcrypt-free hashing via `hashlib.scrypt`. Frontend React 18 + Vite with a hand-written design-system stylesheet (no extra UI dependency).
- Contracts: API under `/api` (e.g. `/api/auth/login`, `/api/decisions`, `/api/decisions/{id}/options`, `/api/options/{id}/items`, `/api/decisions/{id}/finalize`, `/api/decisions/{id}/outcome`). Backend port 8000; Vite dev server port 5173 proxies `/api` to 8000.
- Entities owned: User, Decision, Option, ProCon, Outcome. Scores and Reviewed status are derived.

## Steps
- [ ] **Step 1 – Foundation (backend)**: requirements, config, database, models, schemas (validation per BR-5..7), security helpers, repositories, scoring module, with unit tests for scoring.
- [ ] **Step 2 – Business logic and API (backend)**: services, auth dependency, routers, app entry point, API tests covering auth, decision lifecycle, locking, ties, outcome.
- [ ] **Step 3 – Frontend**: Vite app, API client, auth context, pages (auth, list, editor), components (OptionCard, ComparePanel, FinalizeDialog, OutcomeForm, StatusBadge, ConfirmDialog), stylesheet, with `data-testid` attributes and designed empty/loading/error states.
- [ ] **Step 4 – Documentation**: README with run instructions, .gitignore, unit summary.

## File to User Story Map

| File path | User stories |
|-----------|--------------|
| code/backend/requirements.txt | US-1 Accounts (FR-1); US-2 Record decision (FR-2); US-3 Options (FR-3); US-4 Pros and cons (FR-4); US-5 Scoring (FR-5); US-6 Compare (FR-6); US-7 Save final decision (FR-7); US-8 Review outcomes (FR-8); US-9 History (FR-9) |
| code/backend/pytest.ini | US-5 Scoring (FR-5) |
| code/backend/app/__init__.py | US-1 Accounts (FR-1) |
| code/backend/app/config.py | US-1 Accounts (FR-1) |
| code/backend/app/database.py | US-1 Accounts (FR-1); US-2 Record decision (FR-2) |
| code/backend/app/models.py | US-1 Accounts (FR-1); US-2 Record decision (FR-2); US-3 Options (FR-3); US-4 Pros and cons (FR-4); US-8 Review outcomes (FR-8) |
| code/backend/app/schemas.py | US-1 Accounts (FR-1); US-2 Record decision (FR-2); US-3 Options (FR-3); US-4 Pros and cons (FR-4); US-7 Save final decision (FR-7); US-8 Review outcomes (FR-8) |
| code/backend/app/security.py | US-1 Accounts (FR-1) |
| code/backend/app/scoring.py | US-5 Scoring (FR-5); US-6 Compare (FR-6) |
| code/backend/app/repositories.py | US-2 Record decision (FR-2); US-3 Options (FR-3); US-4 Pros and cons (FR-4); US-8 Review outcomes (FR-8); US-9 History (FR-9) |
| code/backend/app/services.py | US-2 Record decision (FR-2); US-3 Options (FR-3); US-4 Pros and cons (FR-4); US-5 Scoring (FR-5); US-7 Save final decision (FR-7); US-8 Review outcomes (FR-8); US-9 History (FR-9) |
| code/backend/app/deps.py | US-1 Accounts (FR-1) |
| code/backend/app/routers/__init__.py | US-1 Accounts (FR-1) |
| code/backend/app/routers/auth.py | US-1 Accounts (FR-1) |
| code/backend/app/routers/decisions.py | US-2 Record decision (FR-2); US-5 Scoring (FR-5); US-6 Compare (FR-6); US-7 Save final decision (FR-7); US-9 History (FR-9) |
| code/backend/app/routers/options.py | US-3 Options (FR-3); US-4 Pros and cons (FR-4) |
| code/backend/app/routers/outcomes.py | US-8 Review outcomes (FR-8) |
| code/backend/app/main.py | US-1 Accounts (FR-1) |
| code/backend/tests/__init__.py | US-5 Scoring (FR-5) |
| code/backend/tests/conftest.py | US-1 Accounts (FR-1) |
| code/backend/tests/test_scoring.py | US-5 Scoring (FR-5); US-6 Compare (FR-6) |
| code/backend/tests/test_api.py | US-1 Accounts (FR-1); US-2 Record decision (FR-2); US-3 Options (FR-3); US-4 Pros and cons (FR-4); US-7 Save final decision (FR-7); US-8 Review outcomes (FR-8); US-9 History (FR-9) |
| code/frontend/package.json | US-1 Accounts (FR-1) |
| code/frontend/vite.config.js | US-1 Accounts (FR-1) |
| code/frontend/index.html | US-1 Accounts (FR-1) |
| code/frontend/src/main.jsx | US-1 Accounts (FR-1) |
| code/frontend/src/App.jsx | US-1 Accounts (FR-1); US-9 History (FR-9) |
| code/frontend/src/api.js | US-1 Accounts (FR-1); US-2 Record decision (FR-2); US-3 Options (FR-3); US-4 Pros and cons (FR-4); US-7 Save final decision (FR-7); US-8 Review outcomes (FR-8); US-9 History (FR-9) |
| code/frontend/src/auth.jsx | US-1 Accounts (FR-1) |
| code/frontend/src/styles.css | US-1 Accounts (FR-1); US-2 Record decision (FR-2); US-5 Scoring (FR-5); US-6 Compare (FR-6); US-9 History (FR-9) |
| code/frontend/src/pages/AuthPage.jsx | US-1 Accounts (FR-1) |
| code/frontend/src/pages/DecisionListPage.jsx | US-9 History (FR-9); US-2 Record decision (FR-2) |
| code/frontend/src/pages/DecisionEditorPage.jsx | US-2 Record decision (FR-2); US-3 Options (FR-3); US-7 Save final decision (FR-7); US-8 Review outcomes (FR-8) |
| code/frontend/src/components/StatusBadge.jsx | US-9 History (FR-9) |
| code/frontend/src/components/OptionCard.jsx | US-3 Options (FR-3); US-4 Pros and cons (FR-4); US-5 Scoring (FR-5) |
| code/frontend/src/components/ComparePanel.jsx | US-6 Compare (FR-6); US-5 Scoring (FR-5) |
| code/frontend/src/components/FinalizeDialog.jsx | US-7 Save final decision (FR-7) |
| code/frontend/src/components/OutcomeForm.jsx | US-8 Review outcomes (FR-8) |
| code/frontend/src/components/ConfirmDialog.jsx | US-2 Record decision (FR-2) |
| code/.gitignore | US-1 Accounts (FR-1) |
| code/README.md | US-1 Accounts (FR-1); US-2 Record decision (FR-2); US-3 Options (FR-3); US-4 Pros and cons (FR-4); US-5 Scoring (FR-5); US-6 Compare (FR-6); US-7 Save final decision (FR-7); US-8 Review outcomes (FR-8); US-9 History (FR-9) |

Total planned code files: 38.
