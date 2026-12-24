# Performance Test Instructions (version 2)

No performance targets were specified, so no load tests are required. Optional smoke check: make 100 edits to one decision, then confirm `GET /api/decisions/{id}/versions` responds in under 500 ms locally. Each version stores a full JSON snapshot, which is fine at this scale.
