data "aiven_project" "master" {
  project = var.aiven_project_name
}

resource "aiven_pg" "master" {
  project      = data.aiven_project.master.project
  service_name = var.aiven_service_name
  cloud_name   = "do-fra"
  plan         = "hobbyist"
}

resource "aiven_pg_database" "app_db" {
  project       = data.aiven_project.master.project
  service_name  = aiven_pg.master.service_name
  database_name = "banco_master_dados_abertos"
}

resource "aiven_pg_user" "app_user" {
  project      = data.aiven_project.master.project
  service_name = aiven_pg.master.service_name
  username     = "app_master_user"
}
