# Units of Work (Version 2)

## Unit 1: decision-journal (single unit)
A single deployable web application with logical modules:

| Module | Responsibility |
|---|---|
| auth | Register, login, logout, per-user privacy (FR-1) |
| decisions | Decision CRUD, status lifecycle Draft/Decided/Reviewed, history filter and search, delete with confirmation that history is deleted too (FR-2, FR-7, FR-9, FR-16) |
| options | Options with weighted pros and cons (FR-3, FR-4) |
| scoring | Automatic scores, ranking, side-by-side comparison (FR-5, FR-6) |
| outcomes | Outcome note and good/neutral/bad rating (FR-8) |
| versioning (new) | Immutable whole-decision snapshots on significant changes, sequential numbering, author and timestamp, change summary, backfill of version 1 for existing decisions, atomic with the update, cascade delete with the decision (FR-10, FR-13, FR-14, FR-16, FR-17) |
| version-history and diff (new) | List versions newest first, read-only version view, side-by-side diff of any two versions with added/removed/changed highlighting (FR-11, FR-12) |
| restore (new) | Restore a past version as a new version, never altering history, disabled on the current version (FR-15) |
| ui | Responsive frontend for all screens, now including history, version view, compare and restore, with empty, loading and error states |

## Code organization (greenfield)
Single project. Version 1 stays flat in `code/`. Version 2 changes are built in `code/v2/`, copied from `code/` and extended with the versioning modules. Backend API, frontend and database layer remain in one repository.
