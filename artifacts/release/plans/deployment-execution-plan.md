# Deployment Execution Plan

**Project**: bookmark-manager   **Cloud**: AWS   **Region**: us-east-1   **CI**: GitHub Actions

## Resources to create
| # | Resource | Type (Terraform) | Name | Size / tier | Hosts / purpose |
|---|---|---|---|---|---|
| 1 | Resource Group | aws_resourcegroups_group | aidlc-bookmark-manager-90829 | — | Lists every resource of the project in the AWS console |
| 2 | Private network | aws_vpc | bookmark-manager-90829-vpc | 10.42.0.0/16 | Network for the server |
| 3 | Internet gateway | aws_internet_gateway | bookmark-manager-90829-igw | — | Internet access |
| 4 | Public subnet | aws_subnet | bookmark-manager-90829-public-a | 10.42.1.0/24 | Where the server sits |
| 5 | Route table and association | aws_route_table, aws_route_table_association | bookmark-manager-90829-public-rt | — | Sends internet traffic through the gateway |
| 6 | Firewall rule | aws_security_group | bookmark-manager-90829-web-sg | HTTP 80 in, all out | Lets users reach the app. No SSH |
| 7 | Server role and profile | aws_iam_role, aws_iam_instance_profile, role policy attachments | bookmark-manager-90829-server-role | — | Lets the server be managed by Systems Manager and read the app package |
| 8 | Server | aws_instance | bookmark-manager-90829-server | t3.micro, 8 GB gp3 disk, Amazon Linux 2023 | Runs the app and holds the SQLite database |
| 9 | Fixed public address | aws_eip | bookmark-manager-90829-server-ip | — | Keeps the app URL stable |
| 10 | Package bucket | aws_s3_bucket (private, public access blocked) | bookmark-manager-90829-releases-xxxxx | — | Holds the zipped app for deployment |

Every resource is tagged `Project = "bookmark-manager"`, `Purpose` (what it is for), `aidlc_project = "90829"` and `managed_by = "aidlc"`, and is listed in the AWS Resource Group `aidlc-bookmark-manager-90829`. `xxxxx` = 5 random letters, chosen when the resource is created.

## Design mapping
The design has no cloud services of its own. The single FastAPI process with a SQLite file maps to one EC2 instance with its own disk. A managed container or serverless service would lose the database file on restart.

## How it is created
1. The release pipeline runs on GitHub Actions. It installs Terraform, creates the Terraform state bucket if missing, then runs `terraform init`, `plan` and `apply`.
2. The plan and the outputs are committed to `artifacts/release/results/`.

## Not in this step
- The application code is not deployed yet. This creates the infrastructure it will run on. The Deployment stage installs and starts the app.
- No domain name or HTTPS. The app is served over plain HTTP at the public IP.

## Cost note
About $12/month: the server (~$8), the fixed public address (~$3.60) and the disk (~$0.65). The package bucket costs pennies. Everything is billed to the configured AWS account from creation. The Terraform state bucket is separate and negligible.
