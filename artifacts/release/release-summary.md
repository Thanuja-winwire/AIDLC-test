# Release Summary — bookmark-manager

Cloud: AWS, us-east-1. The release pipeline run succeeded. The plan was 16 resources to add, 0 to change and 0 to destroy.

| Resource | Value |
|---|---|
| EC2 instance | `i-02b0b25c255876be0` (t3.micro) |
| Public IP | `34.193.62.32` |
| S3 package bucket | `bookmark-manager-90829-releases-xhxhk` |
| Resource group | `aidlc-bookmark-manager-90829` |

Other resources created: VPC, internet gateway, public subnet, route table and its association, security group (HTTP 80 only), IAM role, role policy, SSM policy attachment and instance profile, Elastic IP, S3 public access block, and a random string used for the bucket name.

The application is not deployed yet. The Deployment stage does that next.
