output "public_ip" {
  value       = aws_eip.server.public_ip
  description = "Fixed public address of the server"
}

output "instance_id" {
  value       = aws_instance.server.id
  description = "EC2 instance id"
}

output "releases_bucket" {
  value       = aws_s3_bucket.releases.bucket
  description = "Bucket for app packages"
}

output "resource_group" {
  value       = aws_resourcegroups_group.project.name
  description = "AWS Resource Group name"
}

output "app_url" {
  value       = "http://${aws_eip.server.public_ip}"
  description = "Address users open"
}

output "health_check_url" {
  value       = "http://${aws_eip.server.public_ip}/api/folders"
  description = "URL the pipeline checks after deploying"
}
