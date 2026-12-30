from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

# config.py is in backend/app/core, so parents[2] is the backend folder
BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Application settings, read from environment variables and .env."""

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Content Automation API"
    app_version: str = "0.1.0"
    environment: str = "development"
    debug: bool = False
    api_v1_prefix: str = "/api/v1"
    cors_origins: list[str] = ["http://localhost:5173"]

    # Placeholders for later steps
    database_url: SecretStr = SecretStr("")
    gemini_api_key: SecretStr = SecretStr("")
    anthropic_api_key: SecretStr = SecretStr("")
    jwt_secret_key: SecretStr = SecretStr("")
    access_token_expire_minutes: int = 30
    cookie_secure: bool = False  # must be true in production (HTTPS)
    upload_dir: Path = BASE_DIR / "storage"
    max_upload_mb: int = 10
    chunk_size: int = 800  # characters
    chunk_overlap: int = 150
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    search_top_k: int = 5
    search_max_distance: float = 0.85  # cosine distance, tuned on the sample documents
    rag_max_context_chars: int = 4000
    gemini_model: str = "gemini-3.8-flash"
    gemini_fallback_model: str = "gemini-3.8-flash"
    gemini_temperature: float | None = None  # None uses the model's default
    gemini_thinking_level: str = "low"
    gemini_max_output_tokens: int = 2048
    gemini_timeout_seconds: int = 25
    x_char_limit: int = 280  # above 280 needs X Premium


@lru_cache
def get_settings() -> Settings:
    """Create the settings once and reuse them."""
    return Settings()