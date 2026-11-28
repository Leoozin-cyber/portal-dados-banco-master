
terraform {
  required_version = ">= 1.6.0"

  required_providers {
    aiven = {
      source  = "Aiven/aiven"
      version = ">= 4.0.0, < 5.0.0"
    }
  }
}

provider "aiven" {}
