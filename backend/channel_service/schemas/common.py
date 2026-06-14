"""Shared Pydantic base classes for the Channel Service."""

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    """Base model that (de)serializes camelCase JSON from snake_case fields."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )


class HealthCheck(BaseModel):
    status: str = "ok"
    service: str = "channel-service"
