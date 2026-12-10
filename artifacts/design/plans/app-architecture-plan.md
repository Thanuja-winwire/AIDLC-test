# Application Architecture Plan: Bookmark Manager

Scope: single unit `bookmark-manager` (Python REST API + SQLite + static web UI), covering FR-1 to FR-12 and US-1 to US-8.

## Plan Checklist
- [x] Generate components.md
- [x] Generate component-methods.md
- [x] Generate services.md
- [x] Generate component-dependency.md
- [x] Generate app-architecture.md (consolidated)
- [x] Validate completeness and consistency

## Questions

## Question 1
How should the backend be layered?

A) Three layers: API routers, service layer (business rules), repository layer (SQL) (Recommended)

B) Two layers: API routers with the SQL inside the service functions

C) Other (please describe after [Answer]: tag below)

[Answer]: A) Three layers: API routers, service layer (business rules), repository layer (SQL) (Recommended)

## Question 2
How should the frontend be built?

A) Vanilla HTML, CSS and JavaScript (ES modules), no build step, served as static files (Recommended)

B) A JavaScript framework with a build step (React or Vue)

C) Server-rendered templates (Jinja2) with light JavaScript

D) Other (please describe after [Answer]: tag below)

[Answer]: A) Vanilla HTML, CSS and JavaScript (ES modules), no build step, served as static files (Recommended)

## Question 3
How should the data access be implemented?

A) Plain `sqlite3` with parameterized queries and an FTS-free `LIKE` search (Recommended for ~10k rows)

B) SQLAlchemy ORM

C) Other (please describe after [Answer]: tag below)

[Answer]: A) Plain `sqlite3` with parameterized queries and an FTS-free `LIKE` search (Recommended for ~10k rows)
