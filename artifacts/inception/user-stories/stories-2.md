# User Stories (Version 2)

Persona: Dana, the Decision Maker. Approach: feature-based. Covers FR-1 to FR-17 (source: `specs-2.md`). US-1 to US-9 carried forward from version 1; US-2 updated; US-10 to US-14 are new.

## US-1 Accounts (FR-1)
As Dana, I want to register, log in and log out so that my decisions are private to me.
- Given I am a new visitor, When I register with email and password, Then an account is created and I am logged in.
- Given I am logged in, When I view the decision list, Then I see only my own decisions.
- Given I enter wrong credentials, When I log in, Then I see a clear error and no access.

## US-2 Record decision (FR-2, FR-16)
As Dana, I want to create, edit and delete a decision with title and context so that I capture what I am deciding.
- Given I am logged in, When I submit a title and context, Then a Draft decision is created with today's date.
- Given a decision exists, When I edit it, Then the change is saved.
- Given a decision exists, When I choose delete, Then a confirmation states that its version history will also be permanently deleted, and the decision is removed only after I confirm.
- Given I submit an empty title, When I save, Then validation blocks it.

## US-3 Options (FR-3)
As Dana, I want to add, edit and remove options so that I can list the alternatives.
- Given a Draft decision, When I add an option, Then it appears in the option list.
- Given an option exists, When I edit or remove it, Then the list updates.
- Given fewer than 2 options, When I try to finalize, Then I am told at least 2 are required.

## US-4 Pros and cons (FR-4)
As Dana, I want to add pros and cons with weights to each option so that I capture what matters.
- Given an option, When I add a pro or con with text and weight 1-5, Then it is saved.
- Given I enter a weight outside 1-5 or non-integer, When I save, Then validation rejects it.
- Given an item exists, When I edit or delete it, Then the option updates.

## US-5 Scoring (FR-5)
As Dana, I want option scores calculated automatically so that I see which option leads.
- Given an option with pros and cons, When items change, Then score = sum of pro weights minus sum of con weights updates live.
- Given multiple options, When I view them, Then they are ranked by score, highest first.

## US-6 Compare (FR-6)
As Dana, I want a side-by-side comparison so that I can weigh options at a glance.
- Given a decision with options, When I open compare, Then each option's pros, cons and score are shown side by side.

## US-7 Save final decision (FR-7)
As Dana, I want to choose a final option with a rationale so that I record what I decided and why.
- Given a Draft decision with 2 or more options, When I select one and optionally add a rationale, Then the decision becomes Decided with a decision date.
- Given a Decided decision, When I view it, Then the chosen option and rationale are shown.

## US-8 Review outcomes (FR-8)
As Dana, I want to record the actual outcome and a rating later so that I learn from my decisions.
- Given a Decided decision, When I add an outcome note and a good/neutral/bad rating, Then it is saved with a reviewed date and the status becomes Reviewed.
- Given a recorded outcome, When I edit it, Then the changes are saved.

## US-9 History (FR-9)
As Dana, I want to list, filter and search my decisions so that I can find past ones.
- Given I have decisions, When I filter by Draft, Decided or Reviewed, Then only matching decisions are listed.
- Given I type part of a title, When I search, Then matching decisions are listed.
- Given I have none, When I open the list, Then a helpful empty state is shown.

## US-10 Automatic versioning (FR-10, FR-13, FR-17)
As Dana, I want a new version saved automatically whenever I make a significant change so that I never lose earlier states of a decision.
- Given I edit the title or context, add or remove an option, or save or change the final decision or outcome, When the change is saved, Then a new immutable version is stored with the next sequential number, timestamp, author and a short change summary of what changed.
- Given I edit only a pro/con text or weight, When I save, Then no new version is created, and the edit appears in the snapshot of the next significant version.
- Given a version is stored, When the decision update fails, Then no version is created (both succeed or neither does).
- Given a decision existed before versioning, When I first open it, Then version 1 is created from its current state.
- Given any version, When anyone tries to edit or delete it individually, Then this is not possible.

## US-11 Version history and attribution (FR-11, FR-14)
As Dana, I want to browse a decision's version history so that I can see what changed, when and by whom.
- Given a decision with versions, When I open its history, Then I see each version's number, date/time, author and change summary, newest first.
- Given the history list, When I open a version, Then I see its full snapshot read-only.
- Given a decision with a single version, When I open its history, Then I see that version and a hint that more appear as I make changes.
- Given the history is loading or fails to load, When I open it, Then I see a designed loading or error state.

## US-12 Compare versions (FR-12)
As Dana, I want to compare any two versions side by side so that I can see exactly what changed.
- Given at least two versions, When I choose two of them, Then a side-by-side diff shows fields, options, pros/cons, final choice and outcome.
- Given the diff, When items differ, Then added, removed and changed items are visually highlighted and distinguishable.
- Given I choose the same version twice, When I compare, Then I am told to pick two different versions.
- Given the two versions are identical, When I compare, Then I see a "no differences" state.

## US-13 Restore a version (FR-15)
As Dana, I want to restore a previous version so that I can go back to an earlier state without losing history.
- Given a past version, When I choose restore and confirm, Then the current decision takes that version's content (including its options, pros/cons, status, final choice and outcome) and a new version is created whose summary says it was restored from version N.
- Given a restore, When it completes, Then no existing version is modified or removed.
- Given I am viewing the current version, When I look at its restore action, Then restore is disabled.

## US-14 Deleting a decision removes its history (FR-16)
As Dana, I want deleting a decision to remove its version history so that nothing of it remains.
- Given a decision with versions, When I confirm deletion, Then the decision and all its versions are permanently deleted.
- Given I cancel the confirmation, When the dialog closes, Then the decision and its versions are unchanged.

## Coverage
FR-1 to FR-9 map to US-1 to US-9 (FR-2 also US-2's delete confirmation). FR-10, FR-13, FR-17 map to US-10; FR-11, FR-14 to US-11; FR-12 to US-12; FR-15 to US-13; FR-16 to US-14 and US-2. All stories use persona Dana.
