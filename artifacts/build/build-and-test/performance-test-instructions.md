# Performance Test Instructions

## Purpose
Light sanity check for a single-user local app; no load or stress campaign is required.

## Targets (from specs NFRs)
- List/search responses under 300 ms with about 1,000 bookmarks.
- Error rate 0%.

## Run
```bash
cd code
export BOOKMARKS_DB=/tmp/perf.db && rm -f $BOOKMARKS_DB
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 &
for i in $(seq 1 1000); do
  curl -s -o /dev/null -X POST http://127.0.0.1:8000/api/bookmarks -H 'Content-Type: application/json' \
    -d "{\"url\":\"https://example.com/$i\",\"title\":\"Item $i\",\"tags\":[\"t$((i%10))\"]}"
done
curl -s -o /dev/null -w "list %{time_total}s\n" "http://127.0.0.1:8000/api/bookmarks"
curl -s -o /dev/null -w "search %{time_total}s\n" "http://127.0.0.1:8000/api/bookmarks?q=item&tag=t3"
```

## Analyze
Both timings should be under 0.3 s. If not, check for missing indexes in `app/db.py` and N+1 tag lookups in the bookmark repository.

## Cleanup
```bash
kill %1; rm -f /tmp/perf.db
```
