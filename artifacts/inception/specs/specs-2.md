# Specification: Decision Journal (Version 2 — adds Versioning)

## 1. Purpose
A multi-user web application where people record important decisions, compare options with weighted pros and cons, save a final decision, and later review the real outcome. Version 2 adds versioning: significant updates to a decision create immutable versions that users can browse, compare and restore, without ever altering history.

## 2. Scope Decisions (from approved answers)
| Topic | Decision |
|---|---|
| Platform | Web app with backend and database; multi-user with login |
| Scoring | Each pro/con has weight 1-5; option score is calculated automatically |
| Outcome review | Outcome note plus rating (good/neutral/bad) on a saved decision |
| Extensions | None enabled (security baseline skipped) |
| Workflow type | Simple |
| V2: What is versioned | Decisions only, as a whole snapshot (title, context, options, pros/cons, final choice, outcome) |
| V2: Significant update | Title/context edits, option add/remove, final decision and outcome changes. Pro/con text or weight tweaks do NOT create a version |
| V2: Authorship | Owner only; "who" is always the owner (no sharing) |
| V2: Comparison | Side-by-side field diff of any two chosen versions |
| V2: Restore | Creates a new version copying old content; history never altered |
| V2: Deletion | Deleting a decision deletes its version history |
| V2: Existing data | Version 1 is created from the current state on first access/migration |

## 3. Functional Requirements
- **FR-1 Accounts**: Users register, log in and log out. Each user sees only their own decisions.
- **FR-2 Record decision**: Create, edit and delete a decision with title, description/context and created date. Status: Draft or Decided.
- **FR-3 Options**: Add, edit and remove 2 or more options on a decision.
- **FR-4 Pros and cons**: Each option has pros and cons. Each item has text and a weight of 1-5.
- **FR-5 Scoring**: Option score = sum of pro weights minus sum of con weights, computed automatically and shown live. Options are ranked by score.
- **FR-6 Compare**: Side-by-side view of options with their pros, cons and scores.
- **FR-7 Save final decision**: Choose one option as the final choice, with an optional rationale. The decision becomes Decided and records the decision date.
- **FR-8 Review outcomes**: On a Decided decision, record the actual outcome note and a rating (good/neutral/bad). The outcome can be edited later.
- **FR-9 History**: List decisions, filterable by status (Draft, Decided, Reviewed) and searchable by title.
- **FR-10 Automatic versioning**: When a significant update occurs (title/context edit, option added or removed, final decision saved or changed, outcome saved or changed), the system stores a new immutable version: a full snapshot of the decision (title, context, status, options with their pros/cons and weights, final choice and rationale, outcome). Each version has a sequential number, timestamp, author (the owner) and a short change summary. Pro/con text and weight edits do not create a version themselves; they appear in the snapshot of the next significant version.
- **FR-11 Version history**: Users can view a decision's list of versions (number, date/time, author, change summary) and open any version read-only.
- **FR-12 Compare versions**: Users choose any two versions and see a side-by-side field diff, with added, removed and changed items highlighted (fields, options, pros/cons, final choice, outcome).
- **FR-13 Track changes**: Each version records what changed relative to the previous version, shown as its change summary and in the diff.
- **FR-14 Attribution**: Each version shows who made it (always the owner) and when.
- **FR-15 Restore**: Users can restore a previous version. Restore creates a new version whose content copies the chosen one and updates the current decision; no existing version is modified or removed. The new version's summary notes it was restored from version N.
- **FR-16 Deletion**: Deleting a decision permanently deletes all its versions (the existing delete confirmation should state this).
- **FR-17 Migration**: Existing decisions without versions get version 1 created from their current state on first access or migration.

## 4. Non-Functional Requirements
- Passwords stored hashed; authenticated access to all decision data, including version history (owner only).
- Versions are append-only and immutable; no API to edit or delete an individual version.
- Version creation and the decision update happen atomically.
- Responsive, polished UI with designed empty, loading and error states, including for history and diff views.
- Input validation (weight is an integer 1-5; at least 2 options before a decision can be finalized).
- Typical single-region deployment; no special scale targets.

## 5. Out of Scope
Review reminders and notifications, sharing or collaboration (so no multi-user attribution), mobile or desktop native apps, data export, per-entity (option/pro/con) histories, manual "save version" control, soft-delete or retention of history after decision deletion, and extension rule sets.

## 6. Key Entities
User, Decision, Option, ProCon (type pro/con, text, weight), Outcome (note, rating, reviewed date), DecisionVersion (decision id, version number, created at, author user id, change summary, snapshot of the decision's full state).

## 7. Assumptions
- Email and password authentication is sufficient.
- The final choice is a single option from the decision's own options.
- A restored decision keeps the restored version's status, final choice and outcome as they were in that snapshot.
- Restoring a snapshot reapplies its options and pros/cons as the current state.
