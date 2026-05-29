# Technical Document Assistant - MVP

MVP para um assistente conversacional técnico para gestão documental de engenharia, operação, manutenção, segurança e normativos técnicos de uma mineradora.

A arquitetura inicial separa claramente:

- **Agente ADK**: interpretação da pergunta, uso de tools e síntese da resposta com fontes.
- **Retrieval API**: busca semântica/híbrida em documentos técnicos usando PostgreSQL + pgvector.
- **Streamlit UI**: interface demonstrativa para conversas e visualização de fontes.
- **Cloud SQL PostgreSQL**: armazenamento de documentos, chunks, metadados e embeddings.
- **Terraform**: provisionamento de APIs, IAM, Artifact Registry, Cloud SQL, Secret Manager, Cloud Run e scaffold para Agent Runtime.

> Observação: o projeto já vem com `EMBEDDINGS_PROVIDER=mock` para testes locais sem custo. Em GCP, altere para `vertexai`.

---

## Estrutura

```text
technical-doc-assistant/
├── agents/
│   └── technical_doc_agent/
├── apps/
│   └── streamlit_ui/
├── database/
│   └── migrations/
├── infra/
│   └── terraform/
├── scripts/
├── services/
│   └── retrieval_api/
├── .env.example
├── Makefile
└── README.md
```

---

## Execução local rápida

### 1. Criar ambiente Python

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r services/retrieval_api/requirements.txt
pip install -r apps/streamlit_ui/requirements.txt
```

### 2. Subir PostgreSQL local com pgvector

```bash
docker compose up -d postgres
```

### 3. Aplicar migration

```bash
make db-migrate-local
```

### 4. Popular dados de exemplo

```bash
make seed-local
```

### 5. Subir Retrieval API

```bash
make run-retrieval-local
```

### 6. Subir Streamlit

Em outro terminal:

```bash
make run-streamlit-local
```

Abra:

```text
http://localhost:8501
```

---

## Variáveis principais

Copie `.env.example` para `.env` e ajuste conforme necessário.

```bash
cp .env.example .env
```

Variáveis mais importantes:

```bash
PROJECT_ID="seu-projeto-gcp"
REGION="us-central1"
EMBEDDINGS_PROVIDER="mock" # mock ou vertexai
EMBEDDING_MODEL="gemini-embedding-001"
EMBEDDING_DIMENSIONS="768"
DATABASE_URL="postgresql+pg8000://technical_docs_app:technical_docs_app@localhost:5432/technical_docs"
RETRIEVAL_API_URL="http://localhost:8080"
```

---

## Deploy no GCP - visão geral

### 1. Configurar variáveis Terraform

Crie `infra/terraform/dev.tfvars`:

export PROJECT_ID="prj-box-crossfit"
export REGION="us-central1"
export ENV="dev"

```hcl
project_id = "seu-projeto-gcp"
region     = "us-central1"
env        = "dev"
```

### 2. Provisionar infraestrutura base

```bash
cd infra/terraform
terraform init
terraform plan -var-file=dev.tfvars
terraform apply -var-file=dev.tfvars
```

### 3. Build e push das imagens

```bash
make gcp-auth PROJECT_ID=seu-projeto-gcp REGION=us-central1
make build-retrieval PROJECT_ID=seu-projeto-gcp REGION=us-central1 ENV=dev
make push-retrieval PROJECT_ID=seu-projeto-gcp REGION=us-central1 ENV=dev
make build-streamlit PROJECT_ID=seu-projeto-gcp REGION=us-central1 ENV=dev
make push-streamlit PROJECT_ID=seu-projeto-gcp REGION=us-central1 ENV=dev
```

### 4. Reaplicar Terraform para atualizar Cloud Run

```bash
cd infra/terraform
terraform apply -var-file=dev.tfvars
```

---

## Agent Runtime

O repositório inclui duas abordagens:

1. `scripts/deploy_agent_runtime.py`: deploy via SDK Python, útil para validação inicial.
2. `infra/terraform/agent_runtime.tf`: scaffold declarativo com `google_vertex_ai_reasoning_engine`.

A recomendação para MVP é validar primeiro via SDK e depois consolidar o deploy declarativo no Terraform, pois o schema do recurso de Reasoning Engine/Agent Runtime pode variar conforme a versão do provider `google-beta`.

---

## Modelo de resposta esperado do assistente

O assistente deve responder sempre que possível com:

- resposta técnica objetiva;
- documentos utilizados;
- código do documento;
- revisão;
- status;
- página;
- seção;
- trecho-base;
- nível de confiança/limitação.

Exemplo:

```text
Com base nos documentos vigentes recuperados, o procedimento recomenda inspeção visual inicial, verificação de bloqueio e teste funcional.

Fontes:
1. P-SEG-001 - Procedimento de Bloqueio e Etiquetagem, Rev. 03, Vigente, p. 4, seção 2.1
2. INS-MEC-022 - Inspeção de Correias Transportadoras, Rev. 05, Vigente, p. 7, seção 4.3
```

---

## Próximos incrementos recomendados

1. API de ingestão documental com upload para Cloud Storage.
2. Extração de texto com Document AI ou parser especializado.
3. Processamento multimodal de diagramas com Gemini.
4. Reranking dos chunks recuperados.
5. Controle de acesso por grupo/área/unidade.
6. Avaliação com LLM-as-a-Judge e gabaritos técnicos.
7. Observabilidade de tokens, latência, tool calls e qualidade de resposta.
