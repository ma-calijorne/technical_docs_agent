output "retrieval_api_url" {
  value = google_cloud_run_v2_service.retrieval_api.uri
}

output "streamlit_ui_url" {
  value = google_cloud_run_v2_service.streamlit_ui.uri
}

output "cloud_sql_connection_name" {
  value = google_sql_database_instance.postgres.connection_name
}

output "raw_documents_bucket" {
  value = google_storage_bucket.raw_documents.name
}

output "retrieval_service_account" {
  value = google_service_account.retrieval_api.email
}

output "agent_runtime_service_account" {
  value = google_service_account.agent_runtime.email
}
