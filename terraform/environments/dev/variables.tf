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


variable "vpc_cidr" {
  description = "CIDR block for CloudBank VPC"
  type        = string
  default     = "10.0.0.0/16"
}

variable "availability_zones" {
  description = "Availability Zones for CloudBank"
  type        = list(string)
  default     = ["ap-south-1a", "ap-south-1b"]
}

variable "public_subnet_cidrs" {
  description = "Public subnet CIDR blocks"
  type        = list(string)
  default     = ["10.0.1.0/24", "10.0.2.0/24"]
}

variable "private_subnet_cidrs" {
  description = "Private application subnet CIDR blocks"
  type        = list(string)
  default     = ["10.0.11.0/24", "10.0.12.0/24"]
}

variable "database_subnet_cidrs" {
  description = "Database subnet CIDR blocks"
  type        = list(string)
  default     = ["10.0.21.0/24", "10.0.22.0/24"]
}

variable "enable_nat_gateway" {
  description = "Enable NAT Gateway for private workloads"
  type        = bool
  default     = true
}

variable "ecr_repository_names" {
  description = "CloudBank microservice ECR repositories"
  type        = set(string)

  default = [
    "account-service",
    "transaction-service",
    "notification-service"
  ]
}

variable "ecr_image_retention_count" {
  description = "Number of recent images to retain"
  type        = number
  default     = 10
}

variable "eks_version" {
  type    = string
  default = "1.36"
}

variable "eks_admin_cidr" {
  type = string
}

variable "rds_instance_class" {
  type    = string
  default = "db.t4g.micro"
}
