# Execution Plan (Version 2)

## What We'll Build
Decision Journal: a multi-user web app where people record important decisions, compare options with weighted pros and cons, save a final choice, and review the real outcome later. **Version 2 adds versioning**: every significant update creates an immutable whole-decision snapshot; users can view history, compare any two versions, see who changed what and when, and restore a previous version (as a new version, never overwriting history).

## Key Features
- Register, log in, and keep decisions private per user
- Options with weighted (1-5) pros and cons and automatic scoring
- Side-by-side comparison and ranking
- Save a final decision with rationale
- Record outcome note and good/neutral/bad rating later
- Filterable, searchable decision history
- NEW: Version history per decision (snapshots on title/context edits, option add/remove, final decision and outcome changes)
- NEW: Read-only view of any version and side-by-side diff of any two versions
- NEW: Author and timestamp per version (owner only)
- NEW: Restore creates a new version copying old content; history is immutable
- NEW: Deleting a decision deletes its versions; existing decisions migrated with a version 1

## Development Approach
Single unit (unchanged):
1. **Decision Journal App** — versioning extends the existing backend API, database and frontend, built into `code/v2/`

## Success Criteria
- FR-1 to FR-9 still working, plus all versioning requirements from specs-2
- Migration creates version 1 for existing decisions
- Automated tests passing and the app starting and running cleanly

## Workflow Selection

> Checked = include (EXECUTE). Unchecked = skip.

### Inception (completed)
- [x] Workspace Detection — completed — greenfield project
- [x] Workflow Type Selection — completed — Simple
- [x] Requirements Analysis — completed — specs-2 approved

### Inception
- [x] User Stories — `inception:user_stories` — optional — add stories for version history, compare, restore
- [x] Units Generation — `inception:units_generation` — optional — still single unit; update unit files and story map for new stories

### Design
- [x] Application Architecture — `design:app_architecture` — required — add version component, service and repository
- [x] Functional Design — `design:functional_design` — required — snapshot rules, diff, restore, migration
- [ ] NFR Requirements — `design:nfr_requirements` — optional — no new scale or performance targets
- [ ] NFR Design — `design:nfr_design` — optional — no NFR requirements stage
- [ ] Infrastructure Design — `design:infrastructure_design` — optional — no infrastructure change
- [ ] Figma Designs — `design:figma_designs` — optional — no Figma designs provided

### Build
- [x] Code Generation — `build:code_generation` — required — implement versioning in code/v2
- [x] Build and Test — `build:build_and_test` — required — updated instructions

### Verify
- [x] Quality Assurance — `verify:quality_assurance` — required — run tests including versioning

### Release
- [ ] Operations — `release:operations` — optional — not requested
- [ ] Deployment — `release:deployment` — optional — not requested
