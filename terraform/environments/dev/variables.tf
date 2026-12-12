variable "aws_region" {
  description = "AWS region for CloudBank infrastructure"
  type        = string
  default     = "ap-south-1"
}

variable "project_name" {
  description = "Name of the CloudBank project"
  type        = string
  default     = "cloudbank"
}

variable "environment" {
  description = "Deployment environment"
  type        = string
  default     = "dev"
}
