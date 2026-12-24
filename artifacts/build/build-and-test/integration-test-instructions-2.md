# Integration Test Instructions (version 2)

Start backend (8000) and frontend (5173) together, then call `http://localhost:5173/api` through the proxy.

## Primary flow (login first)
1. `POST /api/auth/register` then `POST /api/auth/login` -> token.
2. With `Authorization: Bearer <token>`:
   - `POST /api/decisions {"title":"T"}` -> 201.
   - `GET /api/decisions/{id}/versions` -> one version, number 1, summary "Decision created", with author and time.
   - `PATCH /api/decisions/{id}` with a new title -> then list shows version 2.
   - Add two options (new versions), add a pro/con (no new version, count unchanged).
   - `POST /api/decisions/{id}/finalize` and `PUT /api/decisions/{id}/outcome` -> a version each.
   - `GET /api/decisions/{id}/versions/{n}` -> full snapshot.
   - `POST /api/decisions/{id}/versions/1/restore` -> 200, new latest version "Restored from version 1"; decision content equals version 1; earlier versions unchanged. Restoring the current version -> 409.
3. Another user's token on these endpoints -> 404.
4. `DELETE /api/decisions/{id}` -> 204; `GET .../versions` -> 404.

## Migration check
Use a version 1 `decision_journal.db` containing decisions; start the v2 backend; `GET /api/decisions/{id}/versions` returns version 1 "Initial version (migrated)".

## Frontend/backend path contract
Frontend calls and backend routes match, in addition to version 1 paths:
- `GET /api/decisions/{id}/versions`
- `GET /api/decisions/{id}/versions/{n}`
- `POST /api/decisions/{id}/versions/{n}/restore`

Frontend routes: `#/decisions/{id}/versions`, `#/decisions/{id}/versions/{n}`, `#/decisions/{id}/compare/{a}/{b}`.

## Browser check
Open http://localhost:5173, create a decision, edit the title, add options, open "Version history", view a version, select two versions and compare (added/removed/changed highlighted), confirm Restore is disabled on the current version, restore an older version and confirm a new version appears. Delete a decision and confirm the dialog mentions the version history.
