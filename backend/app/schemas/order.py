import uuid
from datetime import datetime

from pydantic import Field

from app.schemas.common import CamelModel, PaginationMeta


class OrderItem(CamelModel):
    name: str = Field(min_length=1)
    qty: int = Field(ge=1)
    price: float = Field(gt=0)


class OrderCreate(CamelModel):
    customer_id: uuid.UUID
    order_date: datetime
    total_amount: float = Field(gt=0)
    items: list[OrderItem]


class OrderUpdate(CamelModel):
    order_date: datetime | None = None
    total_amount: float | None = Field(default=None, gt=0)
    items: list[OrderItem] | None = None


class OrderResponse(CamelModel):
    id: uuid.UUID
    customer_id: uuid.UUID
    order_date: datetime
    total_amount: float
    items: list[OrderItem]


class OrderListResponse(CamelModel):
    data: list[OrderResponse]
    pagination: PaginationMeta
