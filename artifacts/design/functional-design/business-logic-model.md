# Business Logic Model: decision-journal

## Register
1. Validate email format and password length (BR-1, BR-2).
2. Reject if email exists.
3. Hash the password and create the User.
4. Return an authenticated session (token).

## Login
1. Look up the user by email; verify the password hash.
2. On failure return a generic error (BR-3). On success return a token.

## Create decision
Validate title/description (BR-5), create Draft owned by the current user (BR-8).

## Edit option / pro/con
1. Load the decision for the owner (BR-4).
2. If status is Decided, reject (BR-12).
3. Validate fields (BR-5, BR-7) and persist.

## Delete option
Load, check Draft (BR-11), check it is not the final choice (BR-13), delete with its pros/cons.

## Compute scores and ranks
For each option: score = sum(pro weights) - sum(con weights). Sort by score desc. Assign competition ranks so ties share a rank (BR-15, BR-16).

## Compare
Return options with pros, cons, score and rank, ordered by rank then position.

## Finalize decision
1. Load for owner; reject if not Draft (BR-22).
2. Require at least 2 options (BR-18).
3. Require the chosen option to belong to the decision (BR-19).
4. Set status Decided, final_option_id, rationale, decided_at (BR-21).
5. Flag a non-blocking notice if the chosen option is not rank 1 (BR-20).

## Record or edit outcome
1. Load for owner; require status Decided (BR-23).
2. Validate note and rating (BR-24).
3. Create or update the Outcome; set reviewed_at (BR-25).

## Delete decision
Load for owner, delete the decision and all children (BR-9). The UI asks for confirmation first.

## List and search
Query owner's decisions. Apply the status filter: Draft and Decided use the stored status, with Decided excluding those that have an outcome; Reviewed means Decided with an outcome. Apply the title search and sort newest first (BR-10).

## State model
Draft --finalize--> Decided --record outcome--> Reviewed (derived). No backward transitions.
