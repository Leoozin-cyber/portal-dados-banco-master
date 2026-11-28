
output "aiven_project" {
  description = "Nome do projeto Aiven"
  value       = data.aiven_project.master.project
}

output "postgres_service" {
  description = "Nome do serviço PostgreSQL"
  value       = data.aiven_pg.master.service_name
}
