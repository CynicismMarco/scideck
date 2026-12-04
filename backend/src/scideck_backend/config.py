"""Backend settings."""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="SCIDECK_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "SciDeck API"
    environment: str = "development"
    log_level: str = "INFO"
    database_url: str = "sqlite:///./scideck.db"
    ml_service_url: str = "http://localhost:8100"
    ml_timeout: float = Field(default=30.0, gt=0)
    cors_origins: str = "http://localhost:5173,http://localhost:8080"
    seed_demo_data: bool = True

    @property
    def cors_origin_list(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
