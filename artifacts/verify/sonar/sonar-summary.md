# SonarQube Report: Decision Journal (Version 1)

Report-only scan. No code was changed to fix findings.

- **Project:** thanuja-ai-dlc_aidlc-journal-prjct12-86125730 (branch `master`)
- **Dashboard:** https://sonarcloud.io/dashboard?id=thanuja-ai-dlc_aidlc-journal-prjct12-86125730&branch=master
- **Analysis:** SUCCESS, executed 2026-12-24T06:01:12+0000
- **Verdict:** **FAIL** (rule: FAIL when any issue has BLOCKER/HIGH impact)
- **SonarQube quality gate:** OK (all 4 conditions passed)

## Measures

| Metric | Value |
|---|---|
| Coverage (backend) | 61.1% |
| Duplicated lines | 0.0% |
| Lines of code | 1530 |

## Issues: 13 total (1 HIGH, 12 MEDIUM)

### Must-fix (1)

| File | Line | Rule | Message | Effort |
|---|---|---|---|---|
| frontend/src/api.js | 23 | jssecurity:S8476 | Client-Side Request Forgery via unsanitized user input | 20min |

Suggested fix: build request URLs only from a fixed base path and validate or allowlist any part that comes from user input.

### Other issues (12, all MEDIUM)

| File | Line | Rule | Message | Effort |
|---|---|---|---|---|
| backend/app/schemas.py | 6 | python:S8786 | Regex with super-linear backtracking | 20min |
| frontend/src/App.jsx | 47 | javascript:S8786 | Regex with super-linear backtracking | 20min |
| frontend/src/auth.jsx | 19 | javascript:S9383 | Promise not awaited or handled | 5min |
| frontend/src/components/ConfirmDialog.jsx | 11 | javascript:S6848 | Non-native interactive element | 5min |
| frontend/src/components/FinalizeDialog.jsx | 27 | javascript:S6848 | Non-native interactive element | 5min |
| frontend/src/components/FinalizeDialog.jsx | 55 | javascript:S9011 | Button missing explicit `type` | 2min |
| frontend/src/components/OptionCard.jsx | 96 | javascript:S9011 | Button missing explicit `type` | 2min |
| frontend/src/components/OutcomeForm.jsx | 62 | javascript:S9011 | Button missing explicit `type` | 2min |
| frontend/src/pages/AuthPage.jsx | 60 | javascript:S9011 | Button missing explicit `type` | 2min |
| frontend/src/pages/DecisionEditorPage.jsx | 154 | javascript:S9011 | Button missing explicit `type` | 2min |
| frontend/src/pages/DecisionListPage.jsx | 66 | javascript:S9379 | Remove `autoFocus` attribute | 5min |
| frontend/src/pages/DecisionListPage.jsx | 72 | javascript:S9011 | Button missing explicit `type` | 2min |

## By rule

| Rule | Count |
|---|---|
| javascript:S9011 (button `type`) | 6 |
| javascript:S6848 (non-native interactive) | 2 |
| python:S8786 / javascript:S8786 (regex backtracking) | 2 |
| javascript:S9383 (unhandled promise) | 1 |
| javascript:S9379 (autoFocus) | 1 |
| jssecurity:S8476 (client-side request forgery) | 1 |
