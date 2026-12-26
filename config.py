"""Shared, validated configuration for the API and ingestion pipeline."""
from pathlib import Path
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env", env_file_encoding="utf-8", extra="ignore"
    )
    openrouter_api_key: SecretStr | None = None
    embedding_model: str = "all-MiniLM-L6-v2"
    db_path: str = "faiss_index"
    data_dir: str = "data"
    llm_model: str = "openrouter/free"
    llm_base_url: str = "https://openrouter.ai/api/v1"
    llm_timeout_seconds: float = Field(default=45, gt=0)
    similarity_threshold: float = Field(default=2.0, ge=0)
    retrieval_k: int = Field(default=5, ge=1, le=20)
    chunk_size: int = Field(default=800, ge=100)
    chunk_overlap: int = Field(default=150, ge=0)
    rate_limit_per_minute: int = Field(default=10, ge=1)
    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://knowledge-assistant-frontend-production.onrender.com",
    ]

    @property
    def index_path(self) -> Path:
        return BASE_DIR / self.db_path

    @property
    def documents_path(self) -> Path:
        return BASE_DIR / self.data_dir


settings = Settings()
