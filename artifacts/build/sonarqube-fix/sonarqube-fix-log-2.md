# SonarQube Fix Log — round 1

**Scan**: 2026-12-24T06:01:12+0000 · **Scope**: all issues

| Issue | File | Line | Rule | Status | What changed / why not / options |
|---|---|---|---|---|---|
| SQ-be7953a5 | `frontend/src/api.js` | 23 | `jssecurity:S8476` | Fixed | Path ids are URL-encoded and `request` rejects paths not matching a safe same-origin pattern. |
| SQ-4f2ce6b6 | `backend/app/schemas.py` | 6 | `python:S8786` | Fixed | Email regex domain part made unambiguous (labels exclude `.`), removing backtracking. |
| SQ-d6432f74 | `frontend/src/App.jsx` | 47 | `javascript:S8786` | Fixed | Replaced trailing-slash regex with a linear helper. |
| SQ-5787cbef | `frontend/src/auth.jsx` | 19 | `javascript:S9383` | Fixed | Marked promise chain with `void`. |
| SQ-aa39540c | `frontend/src/components/ConfirmDialog.jsx` | 11 | `javascript:S6848` | Fixed | Backdrop given `role="presentation"`. |
| SQ-fe6265af | `frontend/src/components/FinalizeDialog.jsx` | 27 | `javascript:S6848` | Fixed | Backdrop `role="presentation"`; form `role="dialog" aria-modal`. |
| SQ-6eb83900 | `frontend/src/components/FinalizeDialog.jsx` | 55 | `javascript:S9011` | Fixed | Added `type="submit"`. |
| SQ-34b4829e | `frontend/src/components/OptionCard.jsx` | 96 | `javascript:S9011` | Fixed | Added explicit types to all buttons. |
| SQ-17520179 | `frontend/src/components/OutcomeForm.jsx` | 62 | `javascript:S9011` | Fixed | Added explicit types to buttons. |
| SQ-c9ad9a1d | `frontend/src/pages/AuthPage.jsx` | 60 | `javascript:S9011` | Fixed | Added `type="submit"`. |
| SQ-da6a474f | `frontend/src/pages/DecisionEditorPage.jsx` | 154 | `javascript:S9011` | Fixed | Added explicit types to all buttons. |
| SQ-a48a79a5 | `frontend/src/pages/DecisionListPage.jsx` | 66 | `javascript:S9379` | Fixed | Removed `autoFocus`; focus the field via ref when the form opens (same UX). |
| SQ-c3d547a8 | `frontend/src/pages/DecisionListPage.jsx` | 72 | `javascript:S9011` | Fixed | Added explicit types to all buttons. |

## Test changes
None.
