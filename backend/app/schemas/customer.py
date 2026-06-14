import uuid
from datetime import datetime

from pydantic import Field, field_validator

from app.schemas.common import CamelModel, PaginationMeta
from app.schemas.order import OrderItem


def _validate_email(value: str) -> str:
    if "@" not in value or value.startswith("@") or value.endswith("@"):
        raise ValueError("email must be a valid email address")
    return value


class CustomerCreate(CamelModel):
    name: str = Field(min_length=1, max_length=255)
    email: str = Field(min_length=3, max_length=255)
    phone: str | None = Field(default=None, max_length=20)
    city: str | None = Field(default=None, max_length=100)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        return _validate_email(value)


class CustomerUpdate(CamelModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    email: str | None = Field(default=None, min_length=3, max_length=255)
    phone: str | None = Field(default=None, max_length=20)
    city: str | None = Field(default=None, max_length=100)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str | None) -> str | None:
        return _validate_email(value) if value is not None else value


class CustomerResponse(CamelModel):
    id: uuid.UUID
    name: str
    email: str
    phone: str | None = None
    city: str | None = None
    total_spend: float
    order_count: int
    last_order_date: datetime | None = None
    avg_order_value: float
    health_score: int
    churn_risk: str
    created_at: datetime


class CustomerListResponse(CamelModel):
    data: list[CustomerResponse]
    pagination: PaginationMeta


class CustomerOrderSummary(CamelModel):
    id: uuid.UUID
    order_date: datetime
    total_amount: float
    items: list[OrderItem]


class CustomerCommunication(CamelModel):
    id: uuid.UUID
    campaign_id: uuid.UUID
    campaign_name: str
    channel: str
    status: str
    sent_at: datetime | None = None
    delivered_at: datetime | None = None
    opened_at: datetime | None = None


class CustomerDetailResponse(CamelModel):
    customer: CustomerResponse
    orders: list[CustomerOrderSummary]
    communications: list[CustomerCommunication]
