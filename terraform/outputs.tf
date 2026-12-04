output "service_name" {
  description = "Nome do servico PostgreSQL na Aiven"
  value       = aiven_pg.master.service_name
}

output "database_name" {
  description = "Nome do banco de dados criado"
  value       = aiven_pg_database.app_db.database_name
}

output "db_user" {
  description = "Usuario criado para a aplicacao"
  value       = aiven_pg_user.app_user.username
}

output "db_password" {
  description = "Senha do usuario da aplicacao"
  value       = aiven_pg_user.app_user.password
  sensitive   = true
}

output "aiven_db_url" {
  description = "URI de conexao PostgreSQL para o Render"
  value       = "postgresql://${aiven_pg_user.app_user.username}:${urlencode(aiven_pg_user.app_user.password)}@${aiven_pg.master.service_host}:${aiven_pg.master.service_port}/${aiven_pg_database.app_db.database_name}?sslmode=require"
  sensitive   = true
}
output "aiven_db_url" {
  description = "URI de conexao PostgreSQL para o Render"
  value       = "postgresql://${aiven_pg_user.app_user.username}:${urlencode(aiven_pg_user.app_user.password)}@${aiven_pg.master.service_host}:${aiven_pg.master.service_port}/${aiven_pg_database.app_db.database_name}?sslmode=require"
  sensitive   = true
}
