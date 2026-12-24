# Frontend Components (Version 2): decision-journal

Styling: the existing custom stylesheet and its button, muted, badge and dialog classes. No new framework.

## Pages
- **Login / Register**: unchanged.
- **Decision list**: unchanged.
- **Decision editor**: unchanged, plus a "Version history" button with the current version number. Delete opens ConfirmDialog with the history warning.
- **Version history page** (`#/decisions/<id>/history`): list of versions newest first, each showing number, date/time, author, change summary and a "Restored from vN" tag where relevant. The latest is marked "Current". Actions per row: View, Restore (disabled on Current, with a tooltip explaining why). Controls to choose two versions to compare. Designed states: skeleton while loading, empty state (not expected after baseline), error with retry.
- **Version viewer** (`#/decisions/<id>/versions/<n>`): read-only snapshot with title, context, status, options with pros/cons, scores and ranks, final choice, rationale and outcome. A banner shows "Version n of m, saved <time> by <author>". Buttons: Back to history, Restore this version, Compare with...
- **Version diff** (`#/decisions/<id>/compare?from=a&to=b`): side-by-side view of two versions.

## Components
- **VersionHistoryList**: rows, current marker, restore tag, two-version selection (checkboxes) enabling a Compare button only when exactly two different versions are chosen.
- **VersionViewer**: read-only renderer of a snapshot, reusing OptionCard styling in a read-only mode.
- **VersionDiffView**: two columns (older, newer). Added items green, removed red, changed amber with old and new value. Sections for fields, final choice, outcome, and options with nested pros/cons. A "No differences" state when the snapshots are equal in content.
- **diff utility** (`diffSnapshots(a, b)`): pure function returning the classified changes per BR-42, matching options by key and pros/cons by type and text.
- **RestoreDialog**: explains that a new version is created and history is kept (BR-40); shows the version being restored; Confirm and Cancel; handles conflict and error messages.
- **ConfirmDialog**: delete text updated: "This permanently deletes the decision and its entire version history."
- **StatusBadge, OptionCard, ComparePanel, FinalizeDialog, OutcomeForm**: unchanged.

## Key flows
1. Edit a title, add an option or finalize; the history shows a new version.
2. Open history, view a version read-only.
3. Select two versions, open the diff, review highlighted changes.
4. Restore an older version; confirm; a new "Restored from version N" version appears at the top and the editor shows the restored content.
5. Delete a decision; the confirmation warns that history goes with it.

## API integration
- `GET /decisions/{id}/versions` for the history list.
- `GET /decisions/{id}/versions/{n}` for the viewer and for each side of the diff.
- `POST /decisions/{id}/versions/{n}/restore` from RestoreDialog.
- `DELETE /decisions/{id}` for deletion (history removed server-side).
Existing endpoints are unchanged. Paths are encoded with `encodeURIComponent` through the existing client.

## Validation and states
Compare needs two different versions (BR-43). Restore is disabled on the current version (BR-38). Every new page has designed loading, empty and error states; conflict errors show as a banner with next steps. Dialogs use `role="dialog"`, and all buttons have an explicit `type`.
