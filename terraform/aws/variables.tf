variable "aws_region" {
  type    = string
  default = "us-east-1"
}

variable "name_prefix" {
  type    = string
  default = "driftguard"
}

variable "vpc_cidr" {
  type    = string
  default = "10.70.0.0/16"
}

variable "admin_cidr" {
  description = "Trusted administrator CIDR; set to a specific /32, never 0.0.0.0/0."
  type        = string
  validation {
    condition     = can(cidrhost(var.admin_cidr, 0)) && var.admin_cidr != "0.0.0.0/0"
    error_message = "admin_cidr must be a valid restricted CIDR, not 0.0.0.0/0."
  }
}

variable "tags" {
  type = map(string)
  default = {
    Project   = "DriftGuard"
    ManagedBy = "Terraform"
  }
}
