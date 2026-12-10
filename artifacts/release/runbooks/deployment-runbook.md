# Deployment Runbook — bookmark-manager (AWS us-east-1)

## Provision
Run the GitHub Actions workflow `aidlc-release-90829` (push to `artifacts/release/.aidlc-run-release` on branch `aidlc/bookmark-manager`, or run it manually). It runs Terraform init, plan and apply. State is kept in an S3 bucket.

## Resources (from the latest run)
- Server: `i-02b0b25c255876be0` (t3.micro, 8 GB encrypted gp3 disk)
- Public IP: `34.193.62.32` (HTTP, port 80)
- Package bucket: `bookmark-manager-90829-releases-xhxhk`
- Resource group: `aidlc-bookmark-manager-90829` (all resources tagged `aidlc_project = 90829`)

## Access and operations
- There is no SSH. Use AWS Systems Manager Session Manager to get a shell on the server.
- The SQLite database lives on the server's own disk. It is lost if the instance is destroyed.

## Tear down
Run `terraform destroy` against the project's state. Do this only when the project is no longer needed.
