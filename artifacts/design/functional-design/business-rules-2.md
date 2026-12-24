# Business Rules (Version 2): decision-journal

BR-1 to BR-26 are carried forward unchanged except BR-9 (updated below). New rules start at BR-27.

## Accounts (FR-1)
- BR-1: Email must be unique (case-insensitive) and well formed; registration with an existing email is rejected.
- BR-2: Password must be at least 8 characters.
- BR-3: Passwords are stored hashed. Login failure returns a generic message that does not reveal which field was wrong.
- BR-4: Every decision, option, pro/con, outcome and version is accessible only to its owner. Access to another user's record returns "not found".

## Validation (all entities)
- BR-5: Decision title is required, max 200 chars. Description max 5,000. Pro/con text required, max 300. Rationale and outcome note max 2,000.
- BR-6: Text is trimmed; whitespace-only values count as empty.
- BR-7: Pro/con weight must be an integer from 1 to 5.

## Decisions (FR-2, FR-9, FR-16)
- BR-8: A new decision starts as Draft with created_at set.
- BR-9 (updated): A decision may be deleted by its owner after a confirmation in the UI, in any status. Deleting cascades to its options, pros/cons, outcome and all of its versions. The confirmation states that the version history is deleted too.
- BR-10: Listing supports filtering by Draft, Decided or Reviewed, and a case-insensitive title search. Default order is newest first.

## Options and pros/cons (FR-3, FR-4)
- BR-11: Options and pros/cons can be added, edited or removed only while the decision is Draft.
- BR-12: Once a decision is Decided, its options and pros/cons are locked, and edit attempts are rejected with a clear message. Restore (BR-36) is the only action that replaces them.
- BR-13: An option that is the decision's final choice cannot be deleted.
- BR-14: Decision title and description stay editable after Decided; they do not affect scores.

## Scoring (FR-5, FR-6)
- BR-15: score = sum(pro weights) - sum(con weights). An option with no items scores 0. Scores may be negative.
- BR-16: Ranking is by score descending using competition ranking (1, 1, 3).
- BR-17: Scores are computed on every read and never stored.

## Final decision (FR-7)
- BR-18: Finalizing requires a Draft decision with at least 2 options.
- BR-19: The chosen option must belong to the decision.
- BR-20: Ties do not restrict the choice; a non-blocking notice may show when the choice is not top-ranked.
- BR-21: Finalizing sets status Decided, final_option_id, optional rationale and decided_at. Outside of restore, the decision cannot return to Draft.
- BR-22: Finalizing an already Decided decision is rejected.

## Outcomes (FR-8)
- BR-23: An outcome can be recorded only on a Decided decision.
- BR-24: An outcome needs a note (required) and a rating of good, neutral or bad.
- BR-25: An outcome can be edited later, which updates reviewed_at. It cannot be removed or cleared by the user.
- BR-26: A Decided decision with an outcome displays as Reviewed.

## Automatic versioning (FR-10, FR-13, FR-14)
- BR-27: These changes are significant and each creates exactly one new version: title change, description change, option added, option removed, final decision saved, outcome created, outcome edited, and restore.
- BR-28: Pro/con add, edit, remove and weight changes, and option renames or notes edits, do not create a version. They appear in the snapshot of the next significant version.
- BR-29: A version is a full snapshot of the decision state after the change was applied (see domain-entities-2.md).
- BR-30: Version numbers are sequential per decision starting at 1, with no gaps and no reuse.
- BR-31: Each version records created_at, the author (always the owner) and a short change summary derived from what changed. If one request changes several significant fields (for example title and description together), it creates a single version whose summary lists each change.
- BR-32: A change that results in no actual difference (saving the same title again) creates no version.
- BR-33: The decision update and its version are saved atomically. If either fails, neither is saved.
- BR-34: Versions are immutable and append-only. No operation edits or deletes an individual version.
- BR-35: A decision that has no versions (created before versioning) gets version 1 built from its current state the first time it is accessed or migrated (FR-17). Version 1 has the summary "Initial version (migrated)" and the decision's created_at as its timestamp. A newly created decision gets version 1 with the summary "Decision created".

## Restore (FR-15)
- BR-36: Restoring version N replaces the decision's current title, description, status, final choice, rationale, options with pros/cons, and outcome with the content of snapshot N. This is allowed even when the decision is Decided, because it is an explicit, versioned action.
- BR-37: Restore creates a new version (next number) whose snapshot equals snapshot N and whose summary is "Restored from version N". No existing version changes.
- BR-38: Restore is not offered for the current (latest) version.
- BR-39: Restoring recreates options and pros/cons as new records; the final choice is remapped by the snapshot's option key. A restored snapshot's outcome is reinstated; if the snapshot has no outcome, the current outcome is removed as part of the restore.
- BR-40: Restore requires a confirmation in the UI that explains a new version will be created and history is kept.

## Viewing and comparing (FR-11, FR-12)
- BR-41: Version list and version detail are owner-only and read-only, ordered newest first.
- BR-42: Compare needs two different versions of the same decision. Differences are classified as added, removed or changed for: title, description, status, final choice, rationale, outcome, options (matched by key), and pros/cons within matched options (matched by type and text).
- BR-43: Comparing a version with itself is not allowed; the UI asks for two different versions.

## Error behaviour
- Validation failures return field-level messages. State violations (locked, wrong status, fewer than 2 options) return a conflict-type message. Unknown or foreign decision or version numbers return "not found".
