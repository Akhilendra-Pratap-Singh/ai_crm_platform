"""Configuration for the Channel Service (TDD §8.1, §16.3).

A standalone FastAPI app, deployable separately from the CRM backend - it
only needs to know where to send delivery receipts and how to throttle/scale
its simulations.
"""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Where to POST delivery receipts (the CRM's `POST /api/receipts`)
    crm_callback_url: str = "http://localhost:8000/api/receipts"

    # TDD §8.7: cap concurrent simulate_delivery tasks
    max_concurrent_simulations: int = 50

    # Multiplies every simulated delay (TDD §8.3). Keep at 1.0 in
    # production/demo; tests set this near 0 for fast, deterministic runs.
    simulation_time_scale: float = 1.0

    environment: str = "development"

    # Note: deliberately *not* read from the shared `PORT` env var (used by
    # the CRM backend for its own port) - that would collide and start this
    # service on the same port as the CRM. Use CHANNEL_SERVICE_PORT instead.
    port: int = Field(default=8001, validation_alias="CHANNEL_SERVICE_PORT")

    @property
    def is_development(self) -> bool:
        return self.environment == "development"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
