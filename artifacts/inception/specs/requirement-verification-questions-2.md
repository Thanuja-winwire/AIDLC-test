# Requirement Verification Questions — Version 2 (Versioning)

## Decisions carried from earlier versions
| Topic | Decision |
|---|---|
| Platform | Web app, backend + database, multi-user with login |
| Sharing/collaboration | Out of scope in v1 (each user sees only their own decisions) |
| Workflow type | Simple |

## Question 1
What should be versioned?

A) Decisions only, as a whole snapshot (title, context, options, pros/cons, final choice, outcome)

B) Decisions and outcomes as separate version histories

C) Every entity (decision, option, pro/con) with its own history

D) Other (please describe after [Answer]: tag below)

[Answer]: A) Decisions only, as a whole snapshot (title, context, options, pros/cons, final choice, outcome)

## Question 2
What counts as a "significant update" that creates a new version?

A) Any saved change to the decision, its options, pros/cons, final decision or outcome

B) Only title/context edits, option add/remove, final decision and outcome changes (not pro/con text or weight tweaks)

C) The user chooses when to save a version manually

D) Other (please describe after [Answer]: tag below)

[Answer]: B) Only title/context edits, option add/remove, final decision and outcome changes (not pro/con text or weight tweaks)

## Question 3
Who can make changes, given there is no sharing in v1?

A) Only the owner; "who" is always the owner (keeps single-user ownership)

B) Add sharing so several users can edit and be attributed

C) Other (please describe after [Answer]: tag below)

[Answer]: A) Only the owner; "who" is always the owner (keeps single-user ownership)

## Question 4
How should version comparison be shown?

A) Side-by-side field diff of two chosen versions (added/removed/changed items highlighted)

B) Only compare a version against the current one

C) Other (please describe after [Answer]: tag below)

[Answer]: A) Side-by-side field diff of two chosen versions (added/removed/changed items highlighted)

## Question 5
How should restore behave?

A) Restoring creates a new version copying the old content; history is never altered

B) Restore only to a draft preview the user then saves

C) Other (please describe after [Answer]: tag below)

[Answer]: A) Restoring creates a new version copying the old content; history is never altered

## Question 6
What should happen to versions when a decision is deleted?

A) Delete the history with the decision

B) Keep the history but hide it (soft delete)

C) Other (please describe after [Answer]: tag below)

[Answer]: A) Delete the history with the decision

## Question 7
Should existing v1 decisions get a starting version?

A) Yes, create version 1 from current state on first access/migration

B) No, history starts with the next change

C) Other (please describe after [Answer]: tag below)

[Answer]: A) Yes, create version 1 from current state on first access/migration
