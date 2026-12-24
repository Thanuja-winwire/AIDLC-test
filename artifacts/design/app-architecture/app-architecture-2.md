# Application Architecture: Decision Journal (Version 2 — adds Versioning)

## Overview
Single unit, layered monolith: a REST API (routers, services, repositories) and a separate single-page frontend. Auth uses JWT bearer tokens. Scores are computed by the backend on every read. "Reviewed" is derived: a Decided decision with an outcome. Version 2 adds append-only versioning of whole-decision snapshots (source: specs-2.md, stories-2.md, unit-of-work-2.md).

## Version 2 decisions
| Topic | Decision |
|---|---|
| Snapshot storage | One row per version, full decision state as a JSON document in one column |
| Diff location | Frontend: fetches two snapshots and compares locally (no backend DiffService) |
| Version creation | Explicit call from Decision, Option and Outcome services inside the same DB transaction |

## Components
- Backend: AuthModule, DecisionModule, OptionModule, ScoringModule, OutcomeModule, **VersioningModule, VersionHistoryModule, RestoreModule**, Repositories (incl. DecisionVersionRepo, insert and read only).
- Frontend: AuthPages, DecisionListPage, DecisionEditorPage, ComparePanel, FinalizeDialog, OutcomeForm, ConfirmDialog, **VersionHistoryPage, VersionViewer, VersionDiffView, diff utility, RestoreDialog**, ApiClient.

## Key methods
Existing methods are unchanged except that significant changes call versioning. New: `build_snapshot`, `record_version`, `ensure_baseline`, `summarize_change`, `list_versions`, `get_version`, `restore`, `diffSnapshots`.

## Services
AuthService, DecisionService, OptionService, ScoringService, OutcomeService, **VersionService, RestoreService**. All are owner-scoped, including version endpoints.

## Dependencies
Router -> Service -> Repository -> Database. Decision, Option, Outcome and Restore services call VersionService in their own transaction. VersionService calls no other service. The frontend computes diffs locally.

## New endpoints
- `GET /decisions/{id}/versions`
- `GET /decisions/{id}/versions/{n}`
- `POST /decisions/{id}/versions/{n}/restore`
No endpoint edits or deletes a single version.

## Requirement coverage
FR-1 Auth; FR-2, FR-7, FR-9 Decision; FR-3, FR-4 Option; FR-5, FR-6 Scoring and Compare; FR-8 Outcome; FR-10, FR-13, FR-14, FR-17 VersioningModule; FR-11 VersionHistoryModule and VersionHistoryPage; FR-12 diff utility and VersionDiffView; FR-15 RestoreModule and RestoreDialog; FR-16 DecisionService delete and ConfirmDialog.

See components-2.md, component-methods-2.md, services-2.md and component-dependency-2.md for details.
