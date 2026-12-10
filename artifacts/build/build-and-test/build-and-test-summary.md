# Build and Test Summary

Instructions only; nothing was executed in this phase. Execution happens in Verify.

## Build
- **Tool**: Python 3.11+, pip, `code/requirements.txt`
- **Gate**: `python -m compileall -q app tests` must exit 0
- **Run**: `python -m uvicorn app.main:app --host 127.0.0.1 --port 8000` (one process serves API and frontend)

## Tests to run in Verify
| Type | Command | Expected |
|---|---|---|
| Unit/API | `python -m pytest -q --cov=app` | all pass, 80%+ coverage |
| Integration | real-process flow in `integration-test-instructions.md` | all scenarios behave as listed |
| Performance | script in `performance-test-instructions.md` | list/search under 300 ms at 1,000 bookmarks |
| UI smoke | open `/`, screenshot, check against baseline | styled, all states designed |

## Whole-app wiring
Single unit, same-origin `/api` calls, bound to 127.0.0.1:8000: no proxy or port reconciliation needed.

## Status
- **Build / tests**: not yet run
- **Ready for Verification**: Yes

## Next steps
Proceed to the VERIFY phase for pipeline-based execution.
