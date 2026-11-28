
variable "aiven_project_name" {
  description = "Nome do projeto na Aiven"
  type        = string
  default     = "portal-dados-banco-master"
}

variable "aiven_service_name" {
  description = "Nome do serviço PostgreSQL na Aiven"
  type        = string
  default     = "equipe-05-pg"
}
