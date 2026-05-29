locals {
  streamlit_image = "${var.region}-docker.pkg.dev/${var.project_id}/${var.artifact_registry_repo}/streamlit-ui:${var.env}"
}

resource "google_cloud_run_v2_service" "streamlit_ui" {
  name                = "cr-${var.env}-technical-docs-streamlit-ui"
  location            = var.region
  deletion_protection = false

  template {
    service_account = google_service_account.streamlit_ui.email

    containers {
      image = local.streamlit_image

      ports {
        container_port = 8080
      }

      env {
        name  = "RETRIEVAL_API_URL"
        value = google_cloud_run_v2_service.retrieval_api.uri
      }

      env {
        name  = "STREAMLIT_AUTH_ENABLED"
        value = "false"
      }

      resources {
        limits = {
          cpu    = "1"
          memory = "1Gi"
        }
      }
    }

    scaling {
      min_instance_count = 0
      max_instance_count = 3
    }
  }

  depends_on = [
    google_project_service.apis,
    google_artifact_registry_repository.repo,
    google_cloud_run_v2_service.retrieval_api
  ]
}

resource "google_cloud_run_v2_service_iam_member" "streamlit_public" {
  count    = var.enable_public_cloud_run ? 1 : 0
  project  = var.project_id
  location = var.region
  name     = google_cloud_run_v2_service.streamlit_ui.name
  role     = "roles/run.invoker"
  member   = "allUsers"
}
