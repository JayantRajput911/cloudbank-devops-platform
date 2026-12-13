
variable "project_name" {
  description = "Name of the project"
  type        = string
}

variable "environment" {
  description = "Deployment environment"
  type        = string
}

variable "repository_names" {
  description = "Names of microservice ECR repositories"
  type        = set(string)
}

variable "image_retention_count" {
  description = "Number of recent images to retain"
  type        = number
  default     = 10
}

