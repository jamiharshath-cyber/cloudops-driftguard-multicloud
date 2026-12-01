variable "location" {
  type    = string
  default = "East US"
}

variable "name_prefix" {
  type    = string
  default = "driftguard"
}

variable "unique_suffix" {
  description = "Unique eight-character lowercase alphanumeric suffix for globally scoped Azure names."
  type        = string

  validation {
    condition     = can(regex("^[a-z0-9]{8}$", var.unique_suffix))
    error_message = "unique_suffix must contain exactly eight lowercase letters or digits."
  }
}

variable "admin_cidr" {
  description = "Trusted administrator CIDR for inbound SSH; provide a restricted corporate or /32 range."
  type        = string

  validation {
    condition     = can(cidrhost(var.admin_cidr, 0)) && var.admin_cidr != "0.0.0.0/0"
    error_message = "admin_cidr must be a valid restricted CIDR, not 0.0.0.0/0."
  }
}

variable "tags" {
  type = map(string)
  default = {
    Project  = "DriftGuard"
    ManagedBy = "Terraform"
  }
}
