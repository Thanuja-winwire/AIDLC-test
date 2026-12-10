# Integration Test Instructions

## Purpose
There is one unit, so integration means: frontend static files, routers, services, repositories and SQLite working together in one real running process.

## Scenarios

### 1. Frontend to API contract (literal paths)
- Frontend calls (in `app/static/js/api.js`): `/api/bookmarks`, `/api/bookmarks/{id}`, `/api/bookmarks/{id}/favorite`, `/api/folders`, `/api/folders/{id}`, `/api/tags`.
- Check each has a matching registered route in `app/routers/*` and `app/main.py`; call each against the running server and expect a non-404.

### 2. Create, tag, search
- Create a folder, create a bookmark with mixed-case tags, search by substring (title, URL, tag), filter by `folder_id`, `tag`, `favorite`; filters combine with AND.
- Expected: tags stored lowercase; results newest first.

### 3. Duplicate URL
- POST the same trimmed URL twice. Expected: second response is created with `duplicate: true` (per business rules).

### 4. Folder deletion
- Delete a folder holding bookmarks. Expected: bookmarks remain, `folder_id` becomes null (appear under `unfiled=true`).

### 5. Validation errors
- Empty URL, 11 tags, tag over 30 chars, duplicate folder name. Expected: 422/409 with `{"detail","field"}`.

### 6. Persistence
- Stop and restart the server with the same `BOOKMARKS_DB`; data must still be present.

## Setup
```bash
cd code
export BOOKMARKS_DB=/tmp/it.db && rm -f $BOOKMARKS_DB
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 &
```

## Run
Execute the curl calls in `build-instructions.md` (primary flow) plus the scenarios above, e.g. `curl -s "http://127.0.0.1:8000/api/bookmarks?favorite=true"`.

## UI smoke check
Open `http://127.0.0.1:8000`: confirm the page renders styled (sidebar, cards), empty state shows with no data, add-bookmark modal works, favorite toggle and search update the list. Capture a screenshot to review against the UI baseline.

## Cleanup
```bash
kill %1; rm -f /tmp/it.db
```
