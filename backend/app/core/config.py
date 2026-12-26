"""Application configuration for PhishGuard."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

BASE_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """Centralised application configuration."""

    # Application settings
    APP_NAME: str = "PhishGuard"
    APP_VERSION: str = "0.1.0"
    APP_ENV: str = "development"
    DEBUG: bool = False

    # API settings
    FRONTEND_URL: str = "http://localhost:4200"
    BACKEND_PORT: int = 8000

    # Synthetic data settings
    SYNTHETIC_EMAIL_COUNT: int = 3000
    RANDOM_SEED: int = 42

    # PostgreSQL settings
    POSTGRES_USER: str = "phishguard"
    POSTGRES_PASSWORD: SecretStr | None = None
    POSTGRES_DB: str = "phishguard_db"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = Field(default=5434, ge=1, le=65535)

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def database_url(self) -> URL:
        """Build the SQLAlchemy PostgreSQL connection URL."""

        if not self.POSTGRES_PASSWORD:
            raise ValueError("POSTGRES_PASSWORD is not configured.")

        return URL.create(
            drivername="postgresql+psycopg",
            username=self.POSTGRES_USER,
            password=self.POSTGRES_PASSWORD.get_secret_value(),
            host=self.POSTGRES_HOST,
            port=self.POSTGRES_PORT,
            database=self.POSTGRES_DB,
        )


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""

    return Settings()
