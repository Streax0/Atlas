from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = Field(alias="DATABASE_URL")
    atlas_env: str = Field(default="development", alias="ATLAS_ENV")
    cookie_secure: bool = Field(default=False, alias="ATLAS_COOKIE_SECURE")
    session_ttl_hours: int = Field(default=168, alias="ATLAS_SESSION_TTL_HOURS")
    login_max_failures: int = Field(default=5, alias="ATLAS_LOGIN_MAX_FAILURES")
    login_lock_minutes: int = Field(default=15, alias="ATLAS_LOGIN_LOCK_MINUTES")
    cors_origins: str = Field(
        default="http://127.0.0.1:5173,http://localhost:5173",
        alias="ATLAS_CORS_ORIGINS",
    )
    ai_key_secret: str = Field(default="", alias="ATLAS_AI_KEY_SECRET")
    ai_timeout_seconds: float = Field(default=20, alias="ATLAS_AI_TIMEOUT_SECONDS")
    ai_max_retries: int = Field(default=2, alias="ATLAS_AI_MAX_RETRIES")
    ai_retry_backoff_ms: int = Field(default=200, alias="ATLAS_AI_RETRY_BACKOFF_MS")
    ai_max_requests_per_minute: int = Field(default=10, alias="ATLAS_AI_MAX_REQUESTS_PER_MINUTE")
    openai_model: str = Field(default="gpt-4o-mini", alias="ATLAS_OPENAI_MODEL")
    openai_base_url: str = Field(default="https://api.openai.com/v1", alias="ATLAS_OPENAI_BASE_URL")
    storage_dir: str = Field(default=".atlas-storage", alias="ATLAS_STORAGE_DIR")
    max_upload_mb: int = Field(default=25, alias="ATLAS_MAX_UPLOAD_MB")

    @property
    def cors_origin_list(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]

    @property
    def is_production(self) -> bool:
        return self.atlas_env == "production"

    @property
    def cookie_secure_enabled(self) -> bool:
        # Local HTTP stays exempt. Production always sets Secure.
        return self.cookie_secure or self.is_production


@lru_cache
def get_settings() -> Settings:
    # Values come from the environment; DATABASE_URL is required at runtime.
    return Settings()  # type: ignore[call-arg]
