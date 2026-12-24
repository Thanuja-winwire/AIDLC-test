# Business Rules: decision-journal

## Accounts (FR-1)
- BR-1: Email must be unique (case-insensitive) and well formed; registration with an existing email is rejected.
- BR-2: Password must be at least 8 characters.
- BR-3: Passwords are stored hashed. Login failure returns a generic message that does not reveal which field was wrong.
- BR-4: Every decision, option, pro/con and outcome is accessible only to its owner. Access to another user's record returns "not found".

## Validation (all entities)
- BR-5: Decision title is required, max 200 chars. Description max 5,000. Pro/con text required, max 300. Rationale and outcome note max 2,000.
- BR-6: Text is trimmed; whitespace-only values count as empty.
- BR-7: Pro/con weight must be an integer from 1 to 5.

## Decisions (FR-2, FR-9)
- BR-8: A new decision starts as Draft with created_at set.
- BR-9: A decision may be deleted by its owner after a confirmation in the UI, in any status. Deleting cascades to its options, pros/cons and outcome.
- BR-10: Listing supports filtering by Draft, Decided or Reviewed, and a case-insensitive title search. Default order is newest first.

## Options and pros/cons (FR-3, FR-4)
- BR-11: Options and pros/cons can be added, edited or removed only while the decision is Draft.
- BR-12: Once a decision is Decided, its options and pros/cons are locked, and edit attempts are rejected with a clear message.
- BR-13: An option that is the decision's final choice cannot be deleted (it is locked anyway while Decided).
- BR-14: Decision title and description stay editable after Decided; they do not affect scores.

## Scoring (FR-5, FR-6)
- BR-15: score = sum(pro weights) - sum(con weights). An option with no items scores 0. Scores may be negative.
- BR-16: Ranking is by score descending using competition ranking: tied options share a rank (e.g. 1, 1, 3).
- BR-17: Scores are computed on every read and never stored.

## Final decision (FR-7)
- BR-18: Finalizing requires a Draft decision with at least 2 options.
- BR-19: The chosen option must belong to the decision.
- BR-20: Ties do not restrict the choice. The user may choose any option, including one that does not have the top score. The UI may show a non-blocking notice when the choice is not top-ranked.
- BR-21: Finalizing sets status Decided, final_option_id, optional rationale and decided_at. The decision cannot return to Draft.
- BR-22: Finalizing an already Decided decision is rejected.

## Outcomes (FR-8)
- BR-23: An outcome can be recorded only on a Decided decision.
- BR-24: An outcome needs a note (required) and a rating of good, neutral or bad.
- BR-25: An outcome can be edited later, which updates reviewed_at. It cannot be removed or cleared.
- BR-26: A Decided decision with an outcome displays as Reviewed.

## Error behaviour
- Validation failures return field-level messages. State violations (locked, wrong status, fewer than 2 options) return a conflict-type message explaining what to do next.
