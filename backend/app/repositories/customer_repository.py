import logging
import uuid
from collections.abc import Sequence
from decimal import Decimal

from sqlalchemy import ColumnElement, Select, func, select, true

from app.models.customer import Customer
from app.repositories.base import BaseRepository

logger = logging.getLogger(__name__)


class CustomerRepository(BaseRepository[Customer]):
    model = Customer

    async def get_by_email(self, email: str) -> Customer | None:
        stmt = select(Customer).where(Customer.email == email)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_customers(
        self,
        *,
        page: int,
        limit: int,
        search: str | None = None,
        sort_by: str = "created_at",
        sort_order: str = "desc",
        city: str | None = None,
        churn_risk: str | None = None,
    ) -> tuple[Sequence[Customer], int]:
        filters: list[ColumnElement[bool]] = []
        if search:
            pattern = f"%{search}%"
            filters.append(Customer.name.ilike(pattern) | Customer.email.ilike(pattern))
        if city:
            filters.append(Customer.city == city)
        if churn_risk:
            filters.append(Customer.churn_risk == churn_risk)

        base_filter: ColumnElement[bool] = true()
        for clause in filters:
            base_filter = base_filter & clause

        total = await self._count(base_filter)

        sort_column = getattr(Customer, sort_by)
        order_clause = sort_column.desc() if sort_order == "desc" else sort_column.asc()

        stmt: Select = (
            select(Customer)
            .where(base_filter)
            .order_by(order_clause)
            .offset((page - 1) * limit)
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return result.scalars().all(), total

    async def count_with_filter(self, filter_clause: ColumnElement[bool]) -> int:
        return await self._count(filter_clause)

    async def list_with_filter(
        self, filter_clause: ColumnElement[bool], *, limit: int | None = None
    ) -> Sequence[Customer]:
        stmt = select(Customer).where(filter_clause)
        if limit is not None:
            stmt = stmt.limit(limit)
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def list_ids_with_filter(self, filter_clause: ColumnElement[bool]) -> Sequence[uuid.UUID]:
        stmt = select(Customer.id).where(filter_clause)
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def average_health_score_with_filter(self, filter_clause: ColumnElement[bool]) -> float:
        stmt = select(func.coalesce(func.avg(Customer.health_score), 0)).where(filter_clause)
        result = await self.db.execute(stmt)
        return float(result.scalar_one())

    async def get_all_total_spend(self) -> Sequence[Decimal]:
        stmt = select(Customer.total_spend)
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def count_all(self) -> int:
        return await self._count(true())

    async def count_by_churn_risk(self) -> dict[str, int]:
        stmt = select(Customer.churn_risk, func.count()).group_by(Customer.churn_risk)
        result = await self.db.execute(stmt)
        return dict(result.all())

    async def get_top_cities(self, limit: int) -> Sequence[tuple[str, int]]:
        stmt = (
            select(Customer.city, func.count())
            .where(Customer.city.is_not(None))
            .group_by(Customer.city)
            .order_by(func.count().desc())
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return result.all()

    async def create(self, data: dict) -> Customer:
        customer = Customer(**data)
        await self.add(customer)
        logger.debug("Created customer id=%s email=%s", customer.id, customer.email)
        return customer

    async def update(self, customer: Customer, data: dict) -> Customer:
        for key, value in data.items():
            setattr(customer, key, value)
        await self.db.flush()
        logger.debug("Updated customer id=%s fields=%s", customer.id, list(data))
        return customer

    async def _count(self, filter_clause: ColumnElement[bool]) -> int:
        stmt = select(func.count()).select_from(Customer).where(filter_clause)
        result = await self.db.execute(stmt)
        return result.scalar_one()
