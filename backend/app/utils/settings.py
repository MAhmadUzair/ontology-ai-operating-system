from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Ontology-Driven AI Operating System"
    environment: str = "dev"

    # OpenAI
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    openai_embeddings_model: str = "text-embedding-3-small"

    # RAG
    chroma_persist_dir: str = "data/chroma"
    chroma_collection: str = "brand_guidelines"

    # Propagation / logs
    max_logs: int = 5000


settings = Settings()
 
