import logging
import uuid
from collections.abc import Sequence

from sqlalchemy import Row, select
from sqlalchemy.engine import Result

from app.models.campaign import Campaign
from app.models.communication_log import CommunicationLog
from app.models.customer import Customer
from app.repositories.base import BaseRepository

logger = logging.getLogger(__name__)


class CommunicationLogRepository(BaseRepository[CommunicationLog]):
    model = CommunicationLog

    async def bulk_create(self, logs: list[CommunicationLog]) -> Sequence[CommunicationLog]:
        self.db.add_all(logs)
        await self.db.flush()
        logger.debug("Bulk-created %d communication logs", len(logs))
        return logs

    async def list_by_campaign_with_customer(self, campaign_id: uuid.UUID) -> Sequence[Row]:
        stmt = (
            select(CommunicationLog, Customer.name, Customer.email)
            .join(Customer, CommunicationLog.customer_id == Customer.id)
            .where(CommunicationLog.campaign_id == campaign_id)
            .order_by(CommunicationLog.created_at)
        )
        result: Result = await self.db.execute(stmt)
        return result.all()

    async def list_by_customer_with_campaign(self, customer_id: uuid.UUID) -> Sequence[Row]:
        stmt = (
            select(CommunicationLog, Campaign.name)
            .join(Campaign, CommunicationLog.campaign_id == Campaign.id)
            .where(CommunicationLog.customer_id == customer_id)
            .order_by(CommunicationLog.created_at.desc())
        )
        result: Result = await self.db.execute(stmt)
        return result.all()

    async def get_recent_statuses(self, customer_id: uuid.UUID, limit: int) -> Sequence[str]:
        stmt = (
            select(CommunicationLog.status)
            .where(CommunicationLog.customer_id == customer_id)
            .order_by(CommunicationLog.created_at.desc())
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def update(self, log: CommunicationLog, data: dict) -> CommunicationLog:
        for key, value in data.items():
            setattr(log, key, value)
        await self.db.flush()
        logger.debug("Updated communication log id=%s fields=%s", log.id, list(data))
        return log
