
output "aiven_project" {
  description = "Nome do projeto Aiven"
  value       = data.aiven_project.master.project
}

output "postgres_service" {
  description = "Nome do serviço PostgreSQL"
  value       = aiven_pg.master.service_name
}

output "postgres_host" {
  description = "Endereço do servidor PostgreSQL"
  value       = aiven_pg.master.service_host
}

output "postgres_port" {
  description = "Porta do PostgreSQL"
  value       = aiven_pg.master.service_port
}
