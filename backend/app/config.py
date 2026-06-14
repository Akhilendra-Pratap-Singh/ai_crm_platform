from functools import lru_cache
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration, loaded from environment variables / .env."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Database
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/reach"

    # AI (Groq)
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    groq_base_url: str = "https://api.groq.com/openai/v1"

    # Channel Service integration
    channel_service_url: str = "http://localhost:8001"
    crm_callback_url: str = "http://localhost:8000/api/receipts"

    # Runtime
    environment: str = "development"
    cors_origins: str = "http://localhost:3000"
    port: int = 8000

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def sqlalchemy_database_url(self) -> str:
        """database_url with libpq-only query params (e.g. sslmode) stripped.

        asyncpg.connect() has no `sslmode` kwarg, but SQLAlchemy forwards
        unrecognized URL query params straight through as connect kwargs,
        so a `?sslmode=require` URL raises `TypeError: connect() got an
        unexpected keyword argument 'sslmode'`. The equivalent is passed via
        `connect_args` instead (see `database_connect_args`).
        """
        parts = urlsplit(self.database_url)
        query = dict(parse_qsl(parts.query))
        query.pop("sslmode", None)
        return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(query), parts.fragment))

    @property
    def database_connect_args(self) -> dict:
        """asyncpg connect_args derived from database_url's sslmode, if any."""
        sslmode = dict(parse_qsl(urlsplit(self.database_url).query)).get("sslmode")
        return {"ssl": sslmode} if sslmode else {}

    @property
    def is_development(self) -> bool:
        return self.environment == "development"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
