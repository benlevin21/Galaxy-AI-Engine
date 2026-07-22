from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Galaxy AI application settings.

    Values are loaded from environment variables or the .env file.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    #
    # Application
    #

    app_name: str = "Galaxy AI"
    environment: str = "development"
    debug: bool = True

    #
    # Database
    #

    database_url: str = "sqlite:///storage/database/galaxy_ai.db"

    #
    # AI
    #

    default_ai_provider: str = "ollama"
    default_ai_model: str = "qwen3:14b"

    openai_api_key: str | None = None

    ollama_base_url: str = "http://localhost:11434"

    #
    # Workflow
    #

    max_concurrent_workflows: int = 5

    #
    # Logging
    #

    log_level: str = "INFO"

    #
    # Storage
    #

    storage_path: str = "storage"

    #
    # Security
    #

    secret_key: str = Field(
        default="change-me-in-production"
    )


@lru_cache
def get_settings() -> Settings:
    """
    Returns a cached Settings instance.
    """

    return Settings()