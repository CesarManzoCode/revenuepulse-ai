from __future__ import annotations

from functools import lru_cache
from typing import Any

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = Field(default="RevenuePulse AI")
    app_env: str = Field(default="development")
    log_level: str = Field(default="INFO")
    api_v1_prefix: str = Field(default="/api/v1")

    database_url: str = Field(default="postgresql+psycopg://postgres:postgres@db:5432/revenuepulse")
    redis_url: str = Field(default="redis://redis:6379/0")
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:5173"])

    hot_lead_threshold: int = Field(default=78, ge=0, le=100)
    followup_hours: int = Field(default=72, ge=1)
    automations_enabled: bool = Field(default=True)
    enable_llm_recommendations: bool = Field(default=False)

    whatsapp_api_base_url: str | None = None
    whatsapp_api_key: str | None = None
    email_api_base_url: str | None = None
    email_api_key: str | None = None
    llm_api_base_url: str | None = None
    llm_api_key: str | None = None

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: Any) -> list[str]:
        if isinstance(value, list):
            return value
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return ["http://localhost:5173"]


@lru_cache
def get_settings() -> Settings:
    return Settings()
