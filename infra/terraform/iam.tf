resource "google_service_account" "retrieval_api" {
  account_id   = "sa-${var.env}-retrieval-api"
  display_name = "Retrieval API Service Account"
}

resource "google_service_account" "streamlit_ui" {
  account_id   = "sa-${var.env}-streamlit-ui"
  display_name = "Streamlit UI Service Account"
}

resource "google_service_account" "agent_runtime" {
  account_id   = "sa-${var.env}-technical-agent"
  display_name = "Technical Document Agent Runtime Service Account"
}

resource "google_project_iam_member" "retrieval_vertex_user" {
  project = var.project_id
  role    = "roles/aiplatform.user"
  member  = "serviceAccount:${google_service_account.retrieval_api.email}"
}

resource "google_project_iam_member" "agent_vertex_user" {
  project = var.project_id
  role    = "roles/aiplatform.user"
  member  = "serviceAccount:${google_service_account.agent_runtime.email}"
}

resource "google_project_iam_member" "retrieval_cloudsql_client" {
  project = var.project_id
  role    = "roles/cloudsql.client"
  member  = "serviceAccount:${google_service_account.retrieval_api.email}"
}

resource "google_secret_manager_secret_iam_member" "retrieval_db_password_access" {
  secret_id = google_secret_manager_secret.db_password.id
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.retrieval_api.email}"
}
