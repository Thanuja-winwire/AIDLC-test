# Performance Test Instructions

No performance targets were specified (no NFR stage ran), so no load tests are required. Optional smoke check: create 200 decisions for one user and confirm `GET /api/decisions` responds in under 500 ms locally. Scores are computed per read, which is fine at this scale.
