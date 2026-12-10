# Deployment Profile

**Project**: bookmark-manager (id 90829)
**Cloud**: AWS, region us-east-1
**CI system**: GitHub Actions (release pipeline)
**Requirement version**: 1

## Stack (from Design and Build)
| Component | Stack | Notes |
|---|---|---|
| Backend and frontend | Python 3.11, FastAPI served by uvicorn | One process serves the JSON API under `/api` and the static frontend at `/` |
| Database | SQLite file (`BOOKMARKS_DB`, default `bookmarks.db`) | Needs a persistent local disk |
| Health endpoint | none dedicated | The check uses `/`, which returns the frontend |

The design skipped Infrastructure Design. Infrastructure is derived from the app architecture and the code.

## Decisions (defaults, none asked)
- **Hosting**: one small EC2 instance (t3.micro). SQLite needs a disk that persists, which rules out App Runner, Lambda and containers without a volume.
- **Size**: smallest tier that runs the app. Single user, first environment.
- **Network**: the project's own small VPC with one public subnet. No NAT gateway.
- **Access**: HTTP on port 80 open to the internet. No SSH. The instance is managed through AWS Systems Manager.
- **Deployment path** (used in the next stage): the deploy script uploads a zip of the app to a private S3 bucket, then tells the instance to fetch and start it through Systems Manager.
- **Secrets**: the app needs none, so none are created.
- **Domain**: none. The public IP address is the URL. HTTP only, no certificate.
- **Monitoring**: none beyond the instance's built-in status checks.
