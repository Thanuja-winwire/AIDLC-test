# SonarQube Fix Log — round 1

**Scan**: 2026-12-10T12:35:03+0000 · **Scope**: all issues

| Issue | File | Line | Rule | Status | What changed / why not / options |
|---|---|---|---|---|---|
| SQ-b8d5c92a | `app/static/js/app.js` | 29 | `javascript:S9383` | Fixed | Marked un-awaited promise call with `void` (setView). |
| SQ-b8d5c92a-2 | `app/static/js/app.js` | 63 | `javascript:S9383` | Fixed | Marked un-awaited promise call with `void` (setFilters). |
| SQ-b8d5c92a-3 | `app/static/js/app.js` | 90 | `javascript:S9383` | Fixed | Marked un-awaited promise call with `void` (setFilters). |
| SQ-b8d5c92a-4 | `app/static/js/app.js` | 98 | `javascript:S9383` | Fixed | Marked un-awaited promise call with `void` (setFilters). |
| SQ-b8d5c92a-5 | `app/static/js/app.js` | 143 | `javascript:S9383` | Fixed | Marked un-awaited promise call with `void` (setFilters/clearFilters). |
| SQ-b8d5c92a-6 | `app/static/js/app.js` | 166 | `javascript:S9383` | Fixed | Marked startup `refreshAll()` and debounced `setFilters` with `void`. |

## Test changes
None.
