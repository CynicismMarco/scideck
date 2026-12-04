"""ML service settings."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="SCIDECK_ML_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "SciDeck ML"
    log_level: str = "INFO"
    model_dir: Path = Path("models")


@lru_cache
def get_settings() -> Settings:
    return Settings()
