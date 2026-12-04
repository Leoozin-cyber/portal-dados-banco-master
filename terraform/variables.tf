variable "aiven_api_token" {
  description = "Token de API da Aiven"
  type        = string
  sensitive   = true
}

variable "aiven_project_name" {
  description = "Nome do projeto na Aiven"
  type        = string
}

variable "aiven_service_name" {
  description = "Nome do servico PostgreSQL na Aiven (equipe-05-pg)"
  type        = string
}
