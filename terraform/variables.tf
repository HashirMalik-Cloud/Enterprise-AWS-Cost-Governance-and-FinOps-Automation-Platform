variable "aws_region" {
  type        = string
  description = "The AWS region to deploy infrastructure into"
  default     = "us-east-1"
}

variable "environment" {
  type        = string
  description = "Deployment environment name tag"
  default     = "management"
}

variable "notification_email" {
  type        = string
  description = "The email address to receive FinOps anomaly alerts"
  default     = "your-email@example.com" 
}