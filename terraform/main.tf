
data "aiven_project" "master" {
  project = var.aiven_project_name
}

resource "aiven_pg" "master" {
  project      = data.aiven_project.master.project
  service_name = var.aiven_service_name

  cloud_name = "digitalocean-fra"
  plan       = "hobbyist"
  pg_version = "18"
}

import {
  to = aiven_pg.master
  id = "portal-dados-banco-master/equipe-05-pg"
}
