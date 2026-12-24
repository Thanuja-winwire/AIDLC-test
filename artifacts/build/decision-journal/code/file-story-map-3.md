# File to User Story Map (Version 3)

Stories are the approved version 2 stories (`stories-2.md`); version 3 adds no new stories. All paths are under `code/v3/`, which is a copy of `code/v2/`. Files not listed here stay exactly as copied, including the existing v2 tests (`test_api.py`, `test_scoring.py`, `test_versioning.py`, `conftest.py`).

| File path | User stories |
|-----------|--------------|
| code/v3/backend/app/config.py | US-1 Accounts (FR-1) |
| code/v3/backend/app/database.py | US-10 Automatic versioning (FR-10, FR-13, FR-17) |
| code/v3/backend/app/models.py | US-3 Options (FR-3); US-10 Automatic versioning (FR-10, FR-13, FR-17); US-13 Restore a version (FR-15) |
| code/v3/backend/app/versioning.py | US-10 Automatic versioning (FR-10, FR-13, FR-17); US-11 Version history and attribution (FR-11, FR-14); US-12 Compare versions (FR-12) |
| code/v3/backend/app/repositories.py | US-11 Version history and attribution (FR-11, FR-14) |
| code/v3/backend/app/schemas.py | US-13 Restore a version (FR-15) |
| code/v3/backend/app/services.py | US-3 Options (FR-3); US-7 Save final decision (FR-7); US-8 Review outcomes (FR-8); US-10 Automatic versioning (FR-10, FR-13, FR-17) |
| code/v3/backend/app/version_service.py | US-11 Version history and attribution (FR-11, FR-14); US-12 Compare versions (FR-12); US-13 Restore a version (FR-15) |
| code/v3/backend/app/routers/versions.py | US-11 Version history and attribution (FR-11, FR-14); US-13 Restore a version (FR-15) |
| code/v3/backend/app/main.py | US-10 Automatic versioning (FR-10, FR-13, FR-17); US-11 Version history and attribution (FR-11, FR-14) |
| code/v3/backend/.env.example | US-1 Accounts (FR-1) |
| code/v3/backend/tests/test_hardening.py | US-10 Automatic versioning (FR-10, FR-13, FR-17); US-11 Version history and attribution (FR-11, FR-14); US-12 Compare versions (FR-12); US-13 Restore a version (FR-15) |
| code/v3/backend/tests/test_config_safety.py | US-1 Accounts (FR-1) |
| code/v3/frontend/src/api.js | US-11 Version history and attribution (FR-11, FR-14); US-13 Restore a version (FR-15) |
| code/v3/frontend/src/diff.js | US-12 Compare versions (FR-12) |
| code/v3/frontend/src/pages/VersionHistoryPage.jsx | US-11 Version history and attribution (FR-11, FR-14); US-13 Restore a version (FR-15) |
| code/v3/frontend/src/pages/VersionViewerPage.jsx | US-11 Version history and attribution (FR-11, FR-14); US-13 Restore a version (FR-15) |
| code/v3/frontend/src/components/RestoreDialog.jsx | US-13 Restore a version (FR-15) |
| code/v3/frontend/src/styles.css | US-11 Version history and attribution (FR-11, FR-14); US-13 Restore a version (FR-15) |
| code/v3/README.md | US-10 Automatic versioning (FR-10, FR-13, FR-17); US-11 Version history and attribution (FR-11, FR-14); US-12 Compare versions (FR-12); US-13 Restore a version (FR-15) |
