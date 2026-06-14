from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    """Base for all API schemas: snake_case Python <-> camelCase JSON.

    `populate_by_name=True` lets us construct instances from snake_case
    kwargs (e.g. `CustomerResponse(total_spend=...)`) while serializing
    (and accepting) camelCase over the wire. `from_attributes=True` allows
    direct construction from SQLAlchemy ORM objects.
    """

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )


class PaginationMeta(CamelModel):
    page: int
    limit: int
    total: int
    total_pages: int


class HealthCheck(CamelModel):
    status: str
