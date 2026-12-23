# Units of Work

## Unit 1: decision-journal (single unit)
A single deployable web application with logical modules:

| Module | Responsibility |
|---|---|
| auth | Register, login, logout, per-user privacy (FR-1) |
| decisions | Decision CRUD, status lifecycle Draft/Decided/Reviewed, history filter and search (FR-2, FR-7, FR-9) |
| options | Options with weighted pros and cons (FR-3, FR-4) |
| scoring | Automatic scores, ranking, side-by-side comparison (FR-5, FR-6) |
| outcomes | Outcome note and good/neutral/bad rating (FR-8) |
| ui | Responsive frontend for all screens, with empty, loading and error states |

## Code organization (greenfield)
Single project under `code/`, with a backend API, a frontend and a database layer in one repository. Tests sit alongside in `code/tests/`. The structure is finalized in Application Architecture and Code Generation.
