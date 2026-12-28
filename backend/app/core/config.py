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

    # JWT authentication settings
    JWT_SECRET: SecretStr | None = None
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        default=30,
        ge=1,
        le=1440,
    )

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def database_url(self) -> URL:
        """Build the SQLAlchemy database connection URL."""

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

    @property
    def jwt_secret_key(self) -> str:
        """Return the validated JWT signing key."""

        if self.JWT_SECRET is None:
            raise ValueError("JWT_SECRET is not configured.")

        secret = self.JWT_SECRET.get_secret_value()

        if len(secret.encode("utf-8")) < 32:
            raise ValueError("JWT_SECRET must contain at least 32 bytes.")

        return secret


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""

    return Settings()
