terraform {
  required_version = ">= 1.6.0"

  required_providers {
    aiven = {
      source  = "aiven/aiven"
      version = "~> 4.25"
    }
  }

  backend "http" {}
}

provider "aiven" {
  api_token = var.aiven_api_token
}
