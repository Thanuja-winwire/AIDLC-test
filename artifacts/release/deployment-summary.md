# Deployment Summary — bookmark-manager (v1)

- **Live URL:** http://34.193.62.32
- **Health check:** http://34.193.62.32/api/folders — HTTP 200, healthy
- **Checked at:** 2026-12-10T12:47:51Z
- **Cloud:** AWS, us-east-1
- **Server:** t3.micro EC2 instance, app run as a systemd service on port 80
- **Data:** SQLite database in /var/lib/bookmark-manager on the instance's own disk
- **Pipeline run:** https://github.com/Thanuja-winwire/AIDLC-test/actions/runs/48549060626 (succeeded)

## Notes
- Served over plain HTTP; no TLS.
- The app has no /health endpoint, so /api/folders is used as the health check.
