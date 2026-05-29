variable "project_id" {
  type        = string
  description = "ID do projeto GCP."
}

variable "region" {
  type        = string
  description = "Região principal dos recursos."
  default     = "us-central1"
}

variable "env" {
  type        = string
  description = "Ambiente: dev, hml ou prd."
  default     = "dev"
}

variable "db_name" {
  type    = string
  default = "technical_docs"
}

variable "db_user" {
  type    = string
  default = "technical_docs_app"
}

variable "artifact_registry_repo" {
  type    = string
  default = "technical-docs"
}

variable "embedding_dimensions" {
  type    = number
  default = 768
}

variable "embedding_model" {
  type    = string
  default = "gemini-embedding-001"
}

variable "enable_public_cloud_run" {
  type        = bool
  description = "Permite invocação pública dos serviços Cloud Run para demo. Em produção, usar false."
  default     = true
}
