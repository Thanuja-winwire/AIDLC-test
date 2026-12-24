# Integration Test Instructions (version 3)

Start backend (8000) and frontend (5173) together; call `http://localhost:5173/api`.

## Primary flow (login first)
1. Register, then login -> token; use `Authorization: Bearer <token>`.
2. `POST /api/decisions {"title":"T"}` -> 201; `GET .../versions` -> version 1 "Decision created".
3. Edit title, add two options, finalize, save outcome; each creates a version.
4. Read-only GETs: for a decision with no stored versions (legacy DB), `GET .../versions` returns an in-memory "Initial version (migrated)" and a second call does not change the database.
5. Pagination: `GET .../versions?limit=2&offset=0` returns 2 items and header `X-Total-Count` with the full total; `limit=0` or `limit=101` -> 422; plain call still returns a plain list.
6. `GET .../versions/{n}` returns a snapshot with `options[].stable_id`.
7. Restore: `POST .../versions/1/restore` -> 200 and a new "Restored from version 1" version. With body `{"expected_version": <stale number>}` -> 409; with the current number -> 200 (unless it is the current version, which returns 409).
8. Another user's token -> 404. `DELETE` the decision -> 204, then versions -> 404.

## Migration
Start v3 on a v2 database: `options.stable_id` is added and filled; old snapshots still display and diff.

## Production config
`APP_ENV=production` with a weak `SECRET_KEY` or `CORS_ORIGINS=*` must fail at startup.

## Path contract
Frontend calls match backend routes: list (with `limit`/`offset`), get, restore under `/api/decisions/{id}/versions`.

## Browser check
History shows "Showing X of Y" and "Load more"; compare shows options matched by stable identity (a rename is a change, not remove+add); the restore dialog lists concrete warnings; a stale restore (change the decision in another tab first) shows the conflict banner with Reload.
