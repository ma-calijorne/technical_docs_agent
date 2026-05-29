locals {
  retrieval_image = "${var.region}-docker.pkg.dev/${var.project_id}/${var.artifact_registry_repo}/retrieval-api:${var.env}"
}

resource "google_cloud_run_v2_service" "retrieval_api" {
  name                = "cr-${var.env}-technical-docs-retrieval-api"
  location            = var.region
  deletion_protection = false


  template {
    service_account = google_service_account.retrieval_api.email

    containers {
      image = local.retrieval_image

      ports {
        container_port = 8080
      }

      env {
        name  = "PROJECT_ID"
        value = var.project_id
      }

      env {
        name  = "REGION"
        value = var.region
      }

      env {
        name  = "ENV"
        value = var.env
      }

      env {
        name  = "DB_NAME"
        value = var.db_name
      }

      env {
        name  = "DB_USER"
        value = var.db_user
      }

      env {
        name = "DB_PASSWORD"
        value_source {
          secret_key_ref {
            secret  = google_secret_manager_secret.db_password.secret_id
            version = "latest"
          }
        }
      }

      env {
        name  = "INSTANCE_CONNECTION_NAME"
        value = google_sql_database_instance.postgres.connection_name
      }

      env {
        name  = "EMBEDDINGS_PROVIDER"
        value = "vertexai"
      }

      env {
        name  = "EMBEDDING_MODEL"
        value = var.embedding_model
      }

      env {
        name  = "EMBEDDING_DIMENSIONS"
        value = tostring(var.embedding_dimensions)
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
      max_instance_count = 5
    }
  }

  depends_on = [
    google_project_service.apis,
    google_artifact_registry_repository.repo,
    google_sql_database.db,
    google_sql_user.app_user
  ]
}

resource "google_cloud_run_v2_service_iam_member" "retrieval_public" {
  count    = var.enable_public_cloud_run ? 1 : 0
  project  = var.project_id
  location = var.region
  name     = google_cloud_run_v2_service.retrieval_api.name
  role     = "roles/run.invoker"
  member   = "allUsers"
}
