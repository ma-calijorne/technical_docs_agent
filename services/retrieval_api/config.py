from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    project_id: str = ""
    region: str = "us-central1"
    env: str = "dev"

    database_url: Optional[str] = None
    db_name: str = "technical_docs"
    db_user: str = "technical_docs_app"
    db_password: str = ""
    db_host: str = "localhost"
    db_port: int = 5432
    instance_connection_name: Optional[str] = None

    embeddings_provider: str = "mock"  # mock | vertexai
    embedding_model: str = "gemini-embedding-001"
    embedding_dimensions: int = 768


@lru_cache
def get_settings() -> Settings:
    return Settings()
