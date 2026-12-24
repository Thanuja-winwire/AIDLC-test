# Frontend Components: decision-journal

## Pages
- **Login / Register**: email and password forms, inline validation (BR-1, BR-2), generic login error.
- **Decision list**: status filter tabs (All, Draft, Decided, Reviewed), title search, status badges, newest first. Empty state with a "Record your first decision" call to action, loading skeleton, error state with retry.
- **Decision editor**: title and description, options list, add option. Fully editable while Draft; read-only options and pro/cons with a "Locked" indicator once Decided. Delete decision with a confirmation dialog.

## Components
- **OptionCard**: name, pros and cons lists, live score and rank badge. Add/edit/remove pro/con with a weight 1-5 selector (disabled when locked).
- **ComparePanel**: side-by-side options with pros, cons, score and rank; ties show the same rank.
- **FinalizeDialog**: choose an option and enter an optional rationale. Disabled with an explanation if there are fewer than 2 options. Shows a non-blocking notice if the choice is not top-ranked (BR-20).
- **OutcomeForm**: note and good/neutral/bad rating on a Decided decision; editable, no clear action (BR-25).
- **StatusBadge**: Draft, Decided, Reviewed in distinct semantic colours.
- **ConfirmDialog**: for deleting a decision.

## Key flows
1. Register or log in, then see the list.
2. Create a decision, add 2 or more options, add weighted pros/cons, and watch scores update.
3. Compare, then Finalize, which locks the options.
4. Return later, record the outcome, and the decision shows as Reviewed.

## States and feedback
Every page has designed empty, loading and error states. Validation errors show beside the field, and conflict errors show as a banner with next steps.
