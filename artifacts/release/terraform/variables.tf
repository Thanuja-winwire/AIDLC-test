variable "region" {
  type        = string
  description = "AWS region"
  default     = "us-east-1"
}

variable "name_suffix" {
  type        = string
  description = "5-character project id"
  default     = "90829"
}
