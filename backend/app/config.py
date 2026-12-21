from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    google_api_key: str
    google_model: str = "gemini-3.5-flash-lite"
    google_embedding_model: str = "gemini-embedding-2"
    app_api_key: str
    frontend_origins: str = "http://127.0.0.1:5173,http://localhost:5173"
    database_url: str | None = None
    rate_limit_per_minute: int = 30

    chroma_persist_directory: str = "storage/chroma"
    chroma_collection_name: str = "cloudpilot_knowledge"
    documents_directory: str = "data/documents"

    chunk_size: int = 800
    chunk_overlap: int = 120
    vector_top_k: int = 5
    bm25_top_k: int = 5
    final_top_k: int = 5
    max_upload_mb: int = 20

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def chroma_path(self) -> Path:
        return Path(self.chroma_persist_directory)

    @property
    def documents_path(self) -> Path:
        return Path(self.documents_directory)

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.frontend_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
