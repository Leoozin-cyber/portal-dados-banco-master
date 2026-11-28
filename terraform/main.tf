
data "aiven_project" "master" {
  project = var.aiven_project_name
}

resource "aiven_pg" "master" {
  project      = data.aiven_project.master.project
  service_name = var.aiven_service_name

  cloud_name = "do-fra"
  plan       = "hobbyist"

  lifecycle {
    prevent_destroy = true
  }
}

import {
  to = aiven_pg.master
  id = "portal-dados-banco-master/equipe-05-pg"
}
