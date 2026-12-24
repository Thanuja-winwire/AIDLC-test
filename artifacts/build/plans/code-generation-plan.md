# Code Generation Plan: decision-journal (single unit)

## Unit context
- Stories: US-1 to US-9 (all). Dependencies: none (single unit). Inputs: app-architecture.md, business-rules.md (BR-1..26), domain-entities.md, business-logic-model.md, frontend-components.md.
- Stack (no NFR stage ran, so chosen here, Simple scope): Backend Python 3.11 + FastAPI + SQLAlchemy + SQLite, JWT bearer auth, password hashing via `hashlib.scrypt`. Frontend React 18 + Vite with a hand-written design-system stylesheet (no extra UI dependency).
- Contracts: API under `/api` (e.g. `/api/auth/login`, `/api/decisions`, `/api/decisions/{id}/options`, `/api/options/{id}/items`, `/api/decisions/{id}/finalize`, `/api/decisions/{id}/outcome`). Backend port 8000; Vite dev server port 5173 proxies `/api` to 8000.
- Entities owned: User, Decision, Option, ProCon, Outcome. Scores and Reviewed status are derived.

## Steps
- [x] **Step 1 – Foundation (backend)**: requirements, config, database, models, schemas (validation per BR-5..7), security helpers, repositories, scoring module, with unit tests for scoring.
- [x] **Step 2 – Business logic and API (backend)**: services, auth dependency, routers, app entry point, API tests covering auth, decision lifecycle, locking, ties, outcome.
- [x] **Step 3 – Frontend**: Vite app, API client, auth context, pages (auth, list, editor), components (OptionCard, ComparePanel, FinalizeDialog, OutcomeForm, StatusBadge, ConfirmDialog), stylesheet, with `data-testid` attributes and designed empty/loading/error states.
- [x] **Step 4 – Documentation**: README with run instructions, .gitignore, unit summary.

## File to User Story Map

All 38 planned files (approved map, unchanged) were created: backend requirements.txt, pytest.ini, app/{__init__,config,database,models,schemas,security,scoring,repositories,services,deps,main}.py, app/routers/{__init__,auth,decisions,options,outcomes}.py, tests/{__init__,conftest,test_scoring,test_api}.py; frontend package.json, vite.config.js, index.html, src/{main.jsx,App.jsx,api.js,auth.jsx,styles.css}, pages/{AuthPage,DecisionListPage,DecisionEditorPage}.jsx, components/{StatusBadge,OptionCard,ComparePanel,FinalizeDialog,OutcomeForm,ConfirmDialog}.jsx; code/.gitignore, code/README.md. Together they cover US-1 to US-9 (FR-1 to FR-9).

Total planned code files: 38.
