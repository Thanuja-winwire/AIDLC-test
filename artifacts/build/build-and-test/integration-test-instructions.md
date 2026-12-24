# Integration Test Instructions

Start backend (8000) and frontend (5173) together, then exercise the real flow against `http://localhost:5173/api` (through the proxy).

## Primary flow (login first, not just health)
1. `POST /api/auth/register` `{email, password>=8}` -> 201 with token.
2. `POST /api/auth/login` -> 200 with token. Wrong password -> 401.
3. With `Authorization: Bearer <token>`:
   - Write/read Decision: `POST /api/decisions {"title":"T"}` -> 201; `GET /api/decisions/{id}`.
   - Write/read Option: `POST /api/decisions/{id}/options` twice.
   - Write/read ProCon: `POST /api/options/{oid}/items {"type":"pro","text":"x","weight":5}`; check option `score` and `rank` in the response.
   - `POST /api/decisions/{id}/finalize {"option_id":..}` -> status `Decided`; adding options now returns 409.
   - Write/read Outcome: `PUT /api/decisions/{id}/outcome {"note":"ok","rating":"good"}` -> status `Reviewed`.
4. `GET /api/decisions?status=Reviewed` returns the decision.

## Frontend/backend path contract
Frontend calls and backend routes match: `/api/auth/{register,login,me}`, `/api/decisions`, `/api/decisions/{id}`, `/api/decisions/{id}/{options,finalize,outcome}`, `/api/options/{id}`, `/api/options/{id}/items`, `/api/items/{id}`.

## Browser check
Open http://localhost:5173, register, create a decision, add two options with pros/cons, confirm live scores, finalize, then record an outcome and confirm the Reviewed badge.
