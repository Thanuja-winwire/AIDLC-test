# Code Generation Plan (Version 2): decision-journal (single unit)

Built incrementally in `code/v2/`, which starts as a copy of version 1. Only the files listed in the map below are added or modified. Everything else stays as copied.

## Unit context
- Stories: US-1 to US-9 carried forward (US-2 updated); new US-10 to US-14. Dependencies: none (single unit).
- Inputs read: `stories-2.md`, `business-rules-2.md` (BR-27 to BR-43), `domain-entities-2.md`, `business-logic-model-2.md`, `frontend-components-2.md`, `components-2.md`, `services-2.md`, and the current v1 code.
- Stack unchanged: FastAPI + SQLAlchemy + SQLite backend, React + Vite frontend, existing stylesheet. No new dependency.
- New API (under `/api`): `GET /decisions/{id}/versions`, `GET /decisions/{id}/versions/{n}`, `POST /decisions/{id}/versions/{n}/restore`. No endpoint edits or deletes a single version. Existing endpoints keep their paths and shapes, and `GET /decisions/{id}` gains a `current_version` field.
- Entity added: `DecisionVersion` (immutable, JSON snapshot). `Decision` gets a cascade delete to its versions.
- Atomicity (BR-33): version recording adds the row to the session without committing. The service commits once, so the change and its version are saved together.
- Diff runs in the frontend (`diff.js`), so there is no backend diff service.

## Steps
- [ ] **Step 1 – Backend foundation**: `DecisionVersion` model, `versioning.py` (snapshot builder, change summary, record version, baseline migration), version queries in repositories.
- [ ] **Step 2 – Backend services, API and tests**: hook versioning into decision, option, finalize and outcome services; `version_service.py` (list, get, restore); versions router; register in `main.py`; tests for versioning, restore, migration, ownership and delete cascade.
- [ ] **Step 3 – Frontend**: API client methods, routes, `diff.js`, history page, viewer page, diff page, their components, restore dialog, updated delete text, a version-history entry point in the editor, and styles. Designed loading, empty and error states, `role="dialog"` on dialogs, explicit button `type`, `data-testid` attributes.
- [ ] **Step 4 – Documentation**: README updated for versioning and the new endpoints, plus the unit summary.

## File to User Story Map

| File path | User stories |
|-----------|--------------|
| code/v2/backend/app/models.py | US-10 Automatic versioning (FR-10, FR-13, FR-17); US-11 Version history and attribution (FR-11, FR-14); US-13 Restore a version (FR-15); US-14 Deleting a decision removes its history (FR-16) |
| code/v2/backend/app/versioning.py | US-10 Automatic versioning (FR-10, FR-13, FR-17); US-11 Version history and attribution (FR-11, FR-14) |
| code/v2/backend/app/repositories.py | US-10 Automatic versioning (FR-10, FR-13, FR-17); US-11 Version history and attribution (FR-11, FR-14); US-13 Restore a version (FR-15) |
| code/v2/backend/app/services.py | US-2 Record decision (FR-2, FR-16); US-3 Options (FR-3); US-7 Save final decision (FR-7); US-8 Review outcomes (FR-8); US-10 Automatic versioning (FR-10, FR-13, FR-17); US-14 Deleting a decision removes its history (FR-16) |
| code/v2/backend/app/version_service.py | US-11 Version history and attribution (FR-11, FR-14); US-12 Compare versions (FR-12); US-13 Restore a version (FR-15) |
| code/v2/backend/app/routers/versions.py | US-11 Version history and attribution (FR-11, FR-14); US-12 Compare versions (FR-12); US-13 Restore a version (FR-15) |
| code/v2/backend/app/main.py | US-11 Version history and attribution (FR-11, FR-14); US-13 Restore a version (FR-15) |
| code/v2/backend/tests/test_versioning.py | US-10 Automatic versioning (FR-10, FR-13, FR-17); US-11 Version history and attribution (FR-11, FR-14); US-13 Restore a version (FR-15); US-14 Deleting a decision removes its history (FR-16) |
| code/v2/frontend/src/api.js | US-11 Version history and attribution (FR-11, FR-14); US-12 Compare versions (FR-12); US-13 Restore a version (FR-15) |
| code/v2/frontend/src/App.jsx | US-11 Version history and attribution (FR-11, FR-14); US-12 Compare versions (FR-12) |
| code/v2/frontend/src/diff.js | US-12 Compare versions (FR-12) |
| code/v2/frontend/src/pages/VersionHistoryPage.jsx | US-11 Version history and attribution (FR-11, FR-14); US-12 Compare versions (FR-12); US-13 Restore a version (FR-15) |
| code/v2/frontend/src/pages/VersionViewerPage.jsx | US-11 Version history and attribution (FR-11, FR-14); US-13 Restore a version (FR-15) |
| code/v2/frontend/src/pages/VersionDiffPage.jsx | US-12 Compare versions (FR-12) |
| code/v2/frontend/src/pages/DecisionEditorPage.jsx | US-2 Record decision (FR-2, FR-16); US-11 Version history and attribution (FR-11, FR-14); US-14 Deleting a decision removes its history (FR-16) |
| code/v2/frontend/src/components/VersionHistoryList.jsx | US-11 Version history and attribution (FR-11, FR-14); US-12 Compare versions (FR-12); US-13 Restore a version (FR-15) |
| code/v2/frontend/src/components/VersionViewer.jsx | US-11 Version history and attribution (FR-11, FR-14) |
| code/v2/frontend/src/components/VersionDiffView.jsx | US-12 Compare versions (FR-12) |
| code/v2/frontend/src/components/RestoreDialog.jsx | US-13 Restore a version (FR-15) |
| code/v2/frontend/src/components/ConfirmDialog.jsx | US-2 Record decision (FR-2, FR-16); US-14 Deleting a decision removes its history (FR-16) |
| code/v2/frontend/src/styles.css | US-11 Version history and attribution (FR-11, FR-14); US-12 Compare versions (FR-12); US-13 Restore a version (FR-15) |
| code/v2/README.md | US-10 Automatic versioning (FR-10, FR-13, FR-17); US-11 Version history and attribution (FR-11, FR-14); US-12 Compare versions (FR-12); US-13 Restore a version (FR-15); US-14 Deleting a decision removes its history (FR-16) |

Total planned code files: 22 (8 backend, 13 frontend, 1 README). The row count above is 22.
- [x] **Step 1 – Backend foundation**: `DecisionVersion` model, `versioning.py` (snapshot builder, change summary, record version, baseline migration), version queries in repositories.