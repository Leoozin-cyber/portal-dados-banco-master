
# Localizar o projeto existente na Aiven
data "aiven_project" "master" {
  project = var.aiven_project_name
}

# Localizar o PostgreSQL já criado
data "aiven_pg" "master" {
  project      = data.aiven_project.master.project
  service_name = var.aiven_service_name
}
