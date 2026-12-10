# Build Instructions

## Prerequisites
- **Runtime**: Python 3.11+ (stdlib `sqlite3`; no separate DB server)
- **Dependencies**: listed in `code/requirements.txt` (FastAPI, uvicorn, pytest, httpx)
- **Environment variables**: `BOOKMARKS_DB` (optional; SQLite file path, default `code/bookmarks.db`)
- **System**: any OS, ~200 MB disk, no build step for the frontend (static files)

## Build Steps

### 1. Install dependencies
```bash
cd code
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment
```bash
export BOOKMARKS_DB=/tmp/bookmarks-test.db   # optional
```

### 3. Compile check (gate before running anything)
```bash
python -m compileall -q app tests
```
Must exit 0.

### 4. Start the application
```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```
The frontend is served by the same process at `http://127.0.0.1:8000` and calls same-origin `/api/...` paths, so no proxy or second process is needed.

### 5. Verify startup
```bash
curl -s http://127.0.0.1:8000/api/folders      # expect 200 and a JSON list
curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8000/   # expect 200 (index.html)
```

## Primary-flow exercise (must be run; a boot alone is not enough)
```bash
B=http://127.0.0.1:8000/api
curl -s -X POST $B/folders -H 'Content-Type: application/json' -d '{"name":"Reading"}'
curl -s -X POST $B/bookmarks -H 'Content-Type: application/json' \
  -d '{"url":"https://example.com","title":"Example","folder_id":1,"tags":["Python","docs"]}'
curl -s "$B/bookmarks?q=exam&tag=python&folder_id=1"
curl -s -X PUT $B/bookmarks/1/favorite -H 'Content-Type: application/json' -d '{"favorite":true}'
curl -s "$B/bookmarks?favorite=true"
curl -s $B/tags
curl -s -X DELETE $B/folders/1      # bookmark must become unfiled
```
Expected: folder and bookmark created (201); search returns the bookmark; tags are lowercase (`python`, `docs`); favorite filter returns it; after the folder delete, `GET /bookmarks?unfiled=true` still lists it.

## Troubleshooting

### Dependency install fails
- **Cause**: Python older than 3.11 or no network. **Solution**: use Python 3.11+, retry with a reachable package index.

### Port 8000 already in use
- **Cause**: another process. **Solution**: pass `--port 8001` and use that port in the commands above.

### `sqlite3.OperationalError` on start
- **Cause**: `BOOKMARKS_DB` points to an unwritable path. **Solution**: point it to a writable location.
