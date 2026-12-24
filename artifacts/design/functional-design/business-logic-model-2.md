# Business Logic Model (Version 2): decision-journal

Flows from version 1 are kept; those that now create versions are marked **[versioned]**.

## Register / Login
Unchanged: validate (BR-1, BR-2), hash and create user, return a token; generic login failure (BR-3).

## Create decision [versioned]
1. Validate title and description (BR-5).
2. In one transaction: create the Draft (BR-8) and record version 1, "Decision created" (BR-35, BR-33).

## Edit title or description [versioned]
1. Load for owner (BR-4); validate (BR-5).
2. If nothing changed, stop (BR-32).
3. In one transaction: update, then record a version with a summary such as "Title changed" (BR-27, BR-31).

## Add / remove option [versioned]
1. Load for owner; require Draft (BR-11); for removal, the option must not be the final choice (BR-13).
2. In one transaction: apply the change and record a version "Option added: X" or "Option removed: X".

## Edit option name/notes, add/edit/remove pro/con
Require Draft and validate (BR-5, BR-7). Persist only. No version is created (BR-28).

## Compute scores and ranks / Compare options
Unchanged (BR-15, BR-16): score = pros minus cons; competition ranking.

## Finalize decision [versioned]
1. Load for owner; reject if not Draft; require 2+ options; chosen option must belong to the decision (BR-18, BR-19, BR-22).
2. In one transaction: set status, final option, rationale, decided_at, then record a version "Final decision saved: <option>".

## Record or edit outcome [versioned]
1. Load for owner; require Decided; validate (BR-23, BR-24).
2. In one transaction: create or update the Outcome, then record a version "Outcome recorded" or "Outcome edited". If the edit changes nothing, no version (BR-32).

## Record version (shared by all versioned flows)
1. Build the snapshot from the decision's state after the change (BR-29).
2. Next version_number = highest existing + 1 (BR-30).
3. Insert the row with author = owner, created_at = now, the summary and the snapshot. Never update it afterwards (BR-34).

## Ensure baseline (migration, FR-17)
On first access of a decision's history, or in a one-time migration, if the decision has zero versions: build a snapshot from its current state and insert version 1 "Initial version (migrated)" (BR-35). Decisions that already have versions are left alone, so the operation is repeatable.

## List versions
1. Load the decision for the owner; ensure baseline.
2. Return versions newest first: number, created_at, author, summary, restored_from, and a flag for the current version (BR-41).

## View a version
Load the decision for the owner and the version by number; return the snapshot read-only. Scores and ranks for the options are derived from the snapshot's pros/cons when shown. Unknown number returns "not found".

## Compare two versions (frontend)
1. The user picks two different versions (BR-43). The client fetches both snapshots.
2. Field diff: title, description, status, final choice, rationale, and outcome note/rating: unchanged, changed (old to new), added or removed.
3. Options: match by key; keys only in the newer snapshot are added, only in the older are removed, in both are changed if name or notes differ.
4. Pros/cons inside matched options: match by type and text; weight differences are changed, others added or removed.
5. Render with added, removed and changed highlighted (BR-42).

## Restore a version [versioned]
1. Load for owner; ensure the target version exists and is not the current one (BR-38).
2. In one transaction:
   - Replace the decision's fields with the snapshot values (BR-36).
   - Delete current options and pros/cons, recreate them from the snapshot, remap the final choice by option key (BR-39).
   - Reinstate the snapshot's outcome, or remove the current one if the snapshot has none.
   - Record a new version with a snapshot equal to the target and the summary "Restored from version N" (BR-37).
3. No existing version is touched.

## Delete decision [versioned: removes history]
Load for owner; delete the decision, its children and all its versions in one transaction (BR-9). The UI confirmation says the history is deleted too.

## List and search
Unchanged (BR-10): status filters, title search, newest first.

## State model
Draft --finalize--> Decided --record outcome--> Reviewed (derived). The only backward move is a restore to an earlier snapshot, which always creates a new version. Versions are numbered 1..n with no gaps.
