import logging
import uuid
from collections.abc import Sequence
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.customer import Customer
from app.models.order import Order
from app.repositories.order_repository import OrderRepository
from app.schemas.order import OrderCreate, OrderUpdate
from app.services.customer_service import CustomerService
from app.services.exceptions import NotFoundError

logger = logging.getLogger(__name__)


class OrderService:
    def __init__(self, db: AsyncSession, order_repo: OrderRepository, customer_service: CustomerService) -> None:
        self.db = db
        self.order_repo = order_repo
        self.customer_service = customer_service

    async def get_order(self, order_id: uuid.UUID) -> Order:
        order = await self.order_repo.get_by_id(order_id)
        if order is None:
            raise NotFoundError(f"Order {order_id} not found")
        return order

    async def list_orders_by_customer(self, customer_id: uuid.UUID) -> Sequence[Order]:
        await self.customer_service.get_customer(customer_id)
        return await self.order_repo.list_by_customer(customer_id)

    async def list_orders(
        self, *, page: int = 1, limit: int = 20, customer_id: uuid.UUID | None = None
    ) -> tuple[Sequence[Order], int]:
        if customer_id is not None:
            await self.customer_service.get_customer(customer_id)
        return await self.order_repo.list_orders(page=page, limit=limit, customer_id=customer_id)

    async def create_order(self, data: OrderCreate) -> Order:
        """TDD §5.2: ingest an order, then recompute the owning customer's
        purchase aggregates and health score/churn risk."""
        customer = await self.customer_service.get_customer(data.customer_id)

        order = await self.order_repo.create(
            {
                "customer_id": data.customer_id,
                "order_date": data.order_date,
                "total_amount": Decimal(str(data.total_amount)),
                "items": [item.model_dump(by_alias=False) for item in data.items],
            }
        )

        await self._refresh_customer_aggregates(customer)
        await self.customer_service.recompute_health_and_churn(customer)

        await self.db.commit()
        logger.info("Created order id=%s customer_id=%s amount=%s", order.id, customer.id, order.total_amount)
        return order

    async def update_order(self, order_id: uuid.UUID, data: OrderUpdate) -> Order:
        order = await self.get_order(order_id)
        customer = await self.customer_service.get_customer(order.customer_id)

        update_data: dict = {}
        if data.order_date is not None:
            update_data["order_date"] = data.order_date
        if data.total_amount is not None:
            update_data["total_amount"] = Decimal(str(data.total_amount))
        if data.items is not None:
            update_data["items"] = [item.model_dump(by_alias=False) for item in data.items]

        order = await self.order_repo.update(order, update_data)

        if "order_date" in update_data or "total_amount" in update_data:
            await self._refresh_customer_aggregates(customer)
            await self.customer_service.recompute_health_and_churn(customer)

        await self.db.commit()
        logger.info("Updated order id=%s", order.id)
        return order

    async def delete_order(self, order_id: uuid.UUID) -> None:
        order = await self.get_order(order_id)
        customer = await self.customer_service.get_customer(order.customer_id)

        await self.order_repo.delete(order)
        await self._refresh_customer_aggregates(customer)
        await self.customer_service.recompute_health_and_churn(customer)

        await self.db.commit()
        logger.info("Deleted order id=%s", order_id)

    async def _refresh_customer_aggregates(self, customer: Customer) -> None:
        total_spend, order_count, last_order_date = await self.order_repo.get_customer_aggregates(customer.id)
        avg_order_value = (total_spend / order_count) if order_count else Decimal("0")

        customer.total_spend = total_spend
        customer.order_count = order_count
        customer.last_order_date = last_order_date
        customer.avg_order_value = avg_order_value
        await self.db.flush()
