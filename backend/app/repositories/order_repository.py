import logging
import uuid
from collections.abc import Sequence
from datetime import datetime
from decimal import Decimal

from sqlalchemy import ColumnElement, func, select, true

from app.models.order import Order
from app.repositories.base import BaseRepository

logger = logging.getLogger(__name__)


class OrderRepository(BaseRepository[Order]):
    model = Order

    async def list_by_customer(self, customer_id: uuid.UUID) -> Sequence[Order]:
        stmt = (
            select(Order)
            .where(Order.customer_id == customer_id)
            .order_by(Order.order_date.desc())
        )
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def list_orders(
        self, *, page: int, limit: int, customer_id: uuid.UUID | None = None
    ) -> tuple[Sequence[Order], int]:
        base_filter: ColumnElement[bool] = Order.customer_id == customer_id if customer_id else true()

        total_stmt = select(func.count()).select_from(Order).where(base_filter)
        total = (await self.db.execute(total_stmt)).scalar_one()

        stmt = (
            select(Order)
            .where(base_filter)
            .order_by(Order.order_date.desc())
            .offset((page - 1) * limit)
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return result.scalars().all(), total

    async def get_customer_aggregates(self, customer_id: uuid.UUID) -> tuple[Decimal, int, datetime | None]:
        """Recompute total_spend, order_count and last_order_date for a customer
        directly from their orders, so create/update/delete all converge on the
        same source of truth."""
        stmt = select(
            func.coalesce(func.sum(Order.total_amount), 0),
            func.count(Order.id),
            func.max(Order.order_date),
        ).where(Order.customer_id == customer_id)
        result = await self.db.execute(stmt)
        total_spend, order_count, last_order_date = result.one()
        return Decimal(total_spend), order_count, last_order_date

    async def sum_total_amount(self) -> Decimal:
        stmt = select(func.coalesce(func.sum(Order.total_amount), 0))
        result = await self.db.execute(stmt)
        return Decimal(result.scalar_one())

    async def count_all(self) -> int:
        stmt = select(func.count()).select_from(Order)
        result = await self.db.execute(stmt)
        return result.scalar_one()

    async def create(self, data: dict) -> Order:
        order = Order(**data)
        await self.add(order)
        logger.debug("Created order id=%s customer_id=%s", order.id, order.customer_id)
        return order

    async def update(self, order: Order, data: dict) -> Order:
        for key, value in data.items():
            setattr(order, key, value)
        await self.db.flush()
        logger.debug("Updated order id=%s fields=%s", order.id, list(data))
        return order
