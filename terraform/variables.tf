variable "project_prefix" {
  description = "Prefix for all resource names, e.g. focus-demo"
  type        = string
  default     = "focus-demo"
}

variable "aws_region" {
  description = "AWS region for the S3 / Glue / Athena resources"
  type        = string
  default     = "us-east-1"
}
