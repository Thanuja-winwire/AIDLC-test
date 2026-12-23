# Application Architecture Plan: Decision Journal

Scope: single unit `decision-journal`; modules auth, decisions, options, scoring, outcomes, ui (FR-1 to FR-9).

## Plan Steps
- [ ] Generate components.md
- [ ] Generate component-methods.md
- [ ] Generate services.md
- [ ] Generate component-dependency.md
- [ ] Generate app-architecture.md (consolidated)
- [ ] Validate completeness and consistency

## Questions

## Question 1
Which architectural style should the application use?

A) Layered monolith: REST API (routers, services, repositories) plus a separate single-page frontend (Recommended)

B) Server-rendered web app (templates) in one process

C) Other (please describe after [Answer]: tag below)

[Answer]: A) Layered monolith: REST API (routers, services, repositories) plus a separate single-page frontend (Recommended)

## Question 2
Where should option scores be computed?

A) In the backend scoring service on every read, so the stored data is only pros and cons (Recommended)

B) In the frontend only, for live updates

C) Both: backend is authoritative, frontend recalculates live while editing

D) Other (please describe after [Answer]: tag below)

[Answer]: A) In the backend scoring service on every read, so the stored data is only pros and cons (Recommended)

## Question 3
How should the Reviewed status be handled?

A) Derived: a Decided decision with an outcome is shown as Reviewed (Recommended)

B) Stored as an explicit status field

C) Other (please describe after [Answer]: tag below)

[Answer]: A) Derived: a Decided decision with an outcome is shown as Reviewed (Recommended)

## Question 4
How should authentication sessions work?

A) Token-based (JWT) sent in the Authorization header (Recommended)

B) Server-side session cookie

C) Other (please describe after [Answer]: tag below)

[Answer]: A) Token-based (JWT) sent in the Authorization header (Recommended)
