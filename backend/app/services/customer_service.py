import logging
import uuid
from collections.abc import Sequence
from datetime import datetime, timezone

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.customer import Customer
from app.repositories.communication_log_repository import CommunicationLogRepository
from app.repositories.customer_repository import CustomerRepository
from app.repositories.order_repository import OrderRepository
from app.schemas.customer import (
    CustomerCommunication,
    CustomerDetailResponse,
    CustomerOrderSummary,
    CustomerResponse,
)
from app.schemas.order import OrderItem
from app.services import health_scoring
from app.services.exceptions import ConflictError, NotFoundError, ValidationError
from app.utils.constants import CHURN_RISK_LEVELS, CUSTOMER_SORT_FIELDS, ENGAGEMENT_LOOKBACK_LIMIT

logger = logging.getLogger(__name__)

TOP_CITIES_LIMIT = 5


class CustomerService:
    def __init__(
        self,
        db: AsyncSession,
        customer_repo: CustomerRepository,
        order_repo: OrderRepository,
        communication_log_repo: CommunicationLogRepository,
    ) -> None:
        self.db = db
        self.customer_repo = customer_repo
        self.order_repo = order_repo
        self.communication_log_repo = communication_log_repo

    async def get_customer(self, customer_id: uuid.UUID) -> Customer:
        customer = await self.customer_repo.get_by_id(customer_id)
        if customer is None:
            raise NotFoundError(f"Customer {customer_id} not found")
        return customer

    async def list_customers(
        self,
        *,
        page: int = 1,
        limit: int = 20,
        search: str | None = None,
        sort_by: str = "created_at",
        sort_order: str = "desc",
        city: str | None = None,
        churn_risk: str | None = None,
    ) -> tuple[Sequence[Customer], int]:
        if sort_by not in CUSTOMER_SORT_FIELDS:
            raise ValidationError(f"Invalid sortBy '{sort_by}'. Allowed: {', '.join(CUSTOMER_SORT_FIELDS)}")
        if sort_order not in ("asc", "desc"):
            raise ValidationError("sortOrder must be 'asc' or 'desc'")
        if churn_risk is not None and churn_risk not in CHURN_RISK_LEVELS:
            raise ValidationError(f"Invalid churnRisk '{churn_risk}'. Allowed: {', '.join(CHURN_RISK_LEVELS)}")

        return await self.customer_repo.list_customers(
            page=page,
            limit=limit,
            search=search,
            sort_by=sort_by,
            sort_order=sort_order,
            city=city,
            churn_risk=churn_risk,
        )

    async def get_customer_detail(self, customer_id: uuid.UUID) -> CustomerDetailResponse:
        customer = await self.get_customer(customer_id)
        orders = await self.order_repo.list_by_customer(customer_id)
        comm_rows = await self.communication_log_repo.list_by_customer_with_campaign(customer_id)

        return CustomerDetailResponse(
            customer=CustomerResponse.model_validate(customer),
            orders=[
                CustomerOrderSummary(
                    id=order.id,
                    order_date=order.order_date,
                    total_amount=order.total_amount,
                    items=[OrderItem.model_validate(item) for item in order.items],
                )
                for order in orders
            ],
            communications=[
                CustomerCommunication(
                    id=log.id,
                    campaign_id=log.campaign_id,
                    campaign_name=campaign_name,
                    channel=log.channel,
                    status=log.status,
                    sent_at=log.sent_at,
                    delivered_at=log.delivered_at,
                    opened_at=log.opened_at,
                )
                for log, campaign_name in comm_rows
            ],
        )

    async def create_customer(self, data: dict) -> Customer:
        try:
            customer = await self.customer_repo.create(data)
            await self.db.commit()
        except IntegrityError as exc:
            await self.db.rollback()
            raise ConflictError(f"Customer with email '{data.get('email')}' already exists") from exc
        logger.info("Created customer id=%s email=%s", customer.id, customer.email)
        return customer

    async def update_customer(self, customer_id: uuid.UUID, data: dict) -> Customer:
        customer = await self.get_customer(customer_id)
        try:
            customer = await self.customer_repo.update(customer, data)
            await self.db.commit()
        except IntegrityError as exc:
            await self.db.rollback()
            raise ConflictError("Update conflicts with an existing customer") from exc
        logger.info("Updated customer id=%s", customer.id)
        return customer

    async def delete_customer(self, customer_id: uuid.UUID) -> None:
        customer = await self.get_customer(customer_id)
        await self.customer_repo.delete(customer)
        await self.db.commit()
        logger.info("Deleted customer id=%s", customer_id)

    async def get_customer_insights(self) -> dict:
        """Used by the `get_customer_insights` AI tool (TDD §6.2): a quick
        summary of the overall customer base for the copilot to reason about."""
        total_customers = await self.customer_repo.count_all()

        population_spends = await self.customer_repo.get_all_total_spend()
        avg_spend = float(sum(population_spends) / len(population_spends)) if population_spends else 0.0

        churn_counts = await self.customer_repo.count_by_churn_risk()
        churn_rate = (churn_counts.get("high", 0) / total_customers) if total_customers else 0.0

        top_cities = await self.customer_repo.get_top_cities(TOP_CITIES_LIMIT)

        return {
            "totalCustomers": total_customers,
            "avgSpend": round(avg_spend, 2),
            "churnRate": round(churn_rate, 4),
            "topCities": [city for city, _ in top_cities],
        }

    async def recompute_health_and_churn(self, customer: Customer) -> Customer:
        """TDD §12/§13: recompute health_score and churn_risk from the
        customer's current aggregates, the population spend distribution, and
        recent engagement history. Flushes but does not commit - the caller
        owns the transaction boundary."""
        now = datetime.now(timezone.utc)
        days_since_last_order = (now - customer.last_order_date).days if customer.last_order_date else None

        population_spends = await self.customer_repo.get_all_total_spend()
        recent_statuses = await self.communication_log_repo.get_recent_statuses(
            customer.id, ENGAGEMENT_LOOKBACK_LIMIT
        )

        new_health_score = health_scoring.compute_health_score(
            days_since_last_order=days_since_last_order,
            order_count=customer.order_count,
            total_spend=customer.total_spend,
            population_spends=population_spends,
            recent_statuses=recent_statuses,
        )
        new_churn_risk = health_scoring.compute_churn_risk(
            health_score=new_health_score, days_since_last_order=days_since_last_order
        )

        customer.health_score = new_health_score
        customer.churn_risk = new_churn_risk
        await self.db.flush()
        logger.debug(
            "Recomputed health for customer id=%s score=%d churn_risk=%s",
            customer.id,
            new_health_score,
            new_churn_risk,
        )
        return customer
