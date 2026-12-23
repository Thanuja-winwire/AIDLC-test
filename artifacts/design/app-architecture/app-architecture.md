# Application Architecture: Decision Journal

## Overview
Single unit, layered monolith: a REST API (routers, services, repositories) and a separate single-page frontend. Auth uses JWT bearer tokens. Option scores are computed by the backend on every read, so only pros and cons are stored. "Reviewed" is derived: a Decided decision with an outcome.

## Components
- Backend: AuthModule, DecisionModule, OptionModule, ScoringModule, OutcomeModule, Repositories.
- Frontend: AuthPages, DecisionListPage, DecisionEditorPage, ComparePanel, FinalizeDialog, OutcomeForm, ApiClient.

## Key methods
Auth: register, login, get_current_user. Decisions: create, get, update, delete, list(status, search), finalize. Options: option and pro/con CRUD. Scoring: score_option, rank_options. Outcome: set_outcome, get_outcome.

## Services
AuthService, DecisionService, OptionService, ScoringService, OutcomeService. All are owner-scoped.

## Dependencies
Router -> Service -> Repository -> Database. DecisionService uses ScoringService and OutcomeRepo. SPA talks to the API over REST with a bearer token.

## Requirement coverage
FR-1 Auth; FR-2, FR-7, FR-9 Decision; FR-3, FR-4 Option; FR-5, FR-6 Scoring and Compare; FR-8 Outcome.

See components.md, component-methods.md, services.md and component-dependency.md for details.
