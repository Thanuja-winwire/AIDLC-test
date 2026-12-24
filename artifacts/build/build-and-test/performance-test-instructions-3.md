# Performance Test Instructions (version 3)

No performance targets were set; this is optional.

- Create a decision with several hundred versions, then compare `GET .../versions` with and without `limit=20`; the paged call should return fewer rows and a correct `X-Total-Count`.
- Confirm the read-only GETs perform no writes.
- Report observations only; nothing here is a pass/fail gate.
