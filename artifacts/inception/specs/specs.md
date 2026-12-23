# Specification: Decision Journal

## 1. Purpose
A multi-user web application where people record important decisions, compare options with weighted pros and cons, save a final decision, and later review the real outcome.

## 2. Scope Decisions (from approved answers)
| Topic | Decision |
|---|---|
| Platform | Web app with backend and database; multi-user with login |
| Scoring | Each pro/con has weight 1-5; option score is calculated automatically |
| Outcome review | Outcome note plus rating (good/neutral/bad) on a saved decision |
| Extensions | None enabled (security baseline skipped) |
| Workflow type | Simple |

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

## 4. Non-Functional Requirements
- Passwords stored hashed; authenticated access to all decision data.
- Responsive, polished UI with designed empty, loading and error states.
- Input validation (weight is an integer 1-5; at least 2 options before a decision can be finalized).
- Typical single-region deployment; no special scale targets.

## 5. Out of Scope
Review reminders and notifications, sharing or collaboration, mobile or desktop native apps, data export, and extension rule sets.

## 6. Key Entities
User, Decision, Option, ProCon (type pro/con, text, weight), Outcome (note, rating, reviewed date).

## 7. Assumptions
- Email and password authentication is sufficient.
- The final choice is a single option from the decision's own options.
