variable "project_name" {
  description = "Project name for resource naming"
  type        = string
  default     = "castor-recon"
}

variable "environment" {
  description = "Deployment environment"
  type        = string
  default     = "production"
  validation {
    condition     = contains(["development", "staging", "production"], var.environment)
    error_message = "Environment must be development, staging, or production."
  }
}

variable "location" {
  description = "Azure region"
  type        = string
  default     = "eastus2"
}

variable "openai_model" {
  description = "Azure OpenAI model deployment name"
  type        = string
  default     = "gpt-4o"
}

variable "container_image" {
  description = "Container image for the application"
  type        = string
  default     = "castor-recon-agent:latest"
}

variable "min_replicas" {
  description = "Minimum container replicas"
  type        = number
  default     = 1
}

variable "max_replicas" {
  description = "Maximum container replicas"
  type        = number
  default     = 3
}
