# Arquitetura do MVP

```text
[Usuário]
   |
   v
[Streamlit UI - Cloud Run]
   |
   v
[ADK Agent - Agent Runtime]
   |
   |--- tool: search_technical_documents()
   v
[Retrieval API - Cloud Run]
   |
   v
[Cloud SQL PostgreSQL + pgvector]
   |
   v
[documents + document_chunks + embeddings + metadata]
```

## Decisões arquiteturais

1. O agente não acessa diretamente o banco.
2. A busca documental é exposta como tool via API.
3. O Cloud SQL armazena metadados e vetores no mesmo plano transacional.
4. O Cloud Storage deve ser usado como repositório bruto na próxima fase de ingestão.
5. O Streamlit é apenas a UI demonstrativa, não a fronteira de segurança final.

## Próxima fase

Adicionar API de ingestão:

```text
[Upload PDF]
   -> [Cloud Storage]
   -> [Cloud Run Job]
   -> [Parser/OCR/Document AI]
   -> [Chunking]
   -> [Embeddings]
   -> [Cloud SQL + pgvector]
```
