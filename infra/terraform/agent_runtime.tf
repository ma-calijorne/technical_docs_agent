# Agent Runtime / Reasoning Engine scaffold.
#
# Este recurso pode variar levemente conforme a versão do provider google-beta.
# A base abaixo usa o recurso google_vertex_ai_reasoning_engine e um pacote inline
# gerado por scripts/build_agent_source.py.
#
# Recomendação prática:
# 1. Valide o agente com scripts/deploy_agent_runtime.py.
# 2. Ajuste este recurso conforme o schema exato da versão google-beta usada no cliente.
# 3. Depois, consolide o deploy do Agent Runtime no pipeline Terraform.

# data "external" "agent_source" {
#   program = ["python3", "${path.module}/../../scripts/build_agent_source.py"]
#
#   query = {
#     project_root = abspath("${path.module}/../..")
#   }
# }
#
# resource "google_vertex_ai_reasoning_engine" "technical_doc_agent" {
#   provider     = google-beta
#   display_name = "technical-document-assistant-${var.env}"
#   description  = "ADK agent for technical document assistance in mining operations."
#   region       = var.region
#
#   spec {
#     agent_framework = "google-adk"
#     service_account = google_service_account.agent_runtime.email
#
#     package_spec {
#       python_version    = "3.11"
#       entrypoint_module = "technical_doc_agent.agent"
#       entrypoint_object = "agent_engine"
#
#       source_code_spec {
#         inline_source = data.external.agent_source.result.base64
#       }
#
#       requirements {
#         requirements = [
#           "google-adk>=1.0.0",
#           "google-cloud-aiplatform[agent_engines]>=1.93.0",
#           "requests>=2.32.0"
#         ]
#       }
#     }
#
#     deployment_spec {
#       env = {
#         RETRIEVAL_API_URL = google_cloud_run_v2_service.retrieval_api.uri
#       }
#     }
#
#     class_methods = [
#       "stream_query",
#       "create_session",
#       "delete_session",
#       "list_sessions"
#     ]
#   }
# }
