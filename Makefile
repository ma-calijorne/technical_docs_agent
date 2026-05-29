PROJECT_ID ?= your-gcp-project
REGION ?= us-central1
ENV ?= dev
REPO ?= technical-docs
RETRIEVAL_IMAGE := $(REGION)-docker.pkg.dev/$(PROJECT_ID)/$(REPO)/retrieval-api:$(ENV)
STREAMLIT_IMAGE := $(REGION)-docker.pkg.dev/$(PROJECT_ID)/$(REPO)/streamlit-ui:$(ENV)

.PHONY: db-migrate-local seed-local run-retrieval-local run-streamlit-local gcp-auth build-retrieval push-retrieval build-streamlit push-streamlit

LOCAL_DATABASE_URL_PSQL=postgresql://technical_docs_app:technical_docs_app@127.0.0.1:55432/technical_docs
LOCAL_DATABASE_URL_SQLALCHEMY=postgresql+pg8000://technical_docs_app:technical_docs_app@127.0.0.1:55432/technical_docs

db-migrate-local:
	psql $(LOCAL_DATABASE_URL_PSQL) -f database/migrations/001_init_pgvector.sql

seed-local:
	DATABASE_URL=$(LOCAL_DATABASE_URL_SQLALCHEMY) EMBEDDINGS_PROVIDER=mock PYTHONPATH=services/retrieval_api python scripts/seed_sample_data.py

run-retrieval-local:
	cd services/retrieval_api && DATABASE_URL=$(LOCAL_DATABASE_URL_SQLALCHEMY) EMBEDDINGS_PROVIDER=mock uvicorn main:app --host 0.0.0.0 --port 8080 --reload

run-streamlit-local:
	cd apps/streamlit_ui && RETRIEVAL_API_URL=http://127.0.0.1:8080 streamlit run app.py --server.port 8501

gcp-auth:
	gcloud auth configure-docker $(REGION)-docker.pkg.dev --quiet

build-retrieval:
	docker build -t $(RETRIEVAL_IMAGE) services/retrieval_api

push-retrieval:
	docker push $(RETRIEVAL_IMAGE)

build-streamlit:
	docker build -t $(STREAMLIT_IMAGE) apps/streamlit_ui

push-streamlit:
	docker push $(STREAMLIT_IMAGE)
