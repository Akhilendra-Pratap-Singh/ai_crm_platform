import logging
import uuid
from collections.abc import Sequence

from sqlalchemy import ColumnElement, func, select, true, update

from app.models.campaign import Campaign
from app.repositories.base import BaseRepository

logger = logging.getLogger(__name__)


class CampaignRepository(BaseRepository[Campaign]):
    model = Campaign

    async def list_campaigns(
        self, *, page: int, limit: int, status: str | None = None
    ) -> tuple[Sequence[Campaign], int]:
        base_filter: ColumnElement[bool] = Campaign.status == status if status else true()

        total = await self._count(base_filter)

        stmt = (
            select(Campaign)
            .where(base_filter)
            .order_by(Campaign.created_at.desc())
            .offset((page - 1) * limit)
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return result.scalars().all(), total

    async def get_recent(self, limit: int = 5) -> Sequence[Campaign]:
        stmt = select(Campaign).order_by(Campaign.created_at.desc()).limit(limit)
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def count_all(self) -> int:
        return await self._count(true())

    async def increment_counters(self, campaign_id: uuid.UUID, **deltas: int) -> Campaign:
        """Atomically increment funnel counter columns (e.g. total_delivered=1)."""
        values = {column: getattr(Campaign, column) + delta for column, delta in deltas.items() if delta}
        if values:
            stmt = (
                update(Campaign)
                .where(Campaign.id == campaign_id)
                .values(**values)
                .execution_options(synchronize_session="fetch")
            )
            await self.db.execute(stmt)
            await self.db.flush()

        campaign = await self.get_by_id(campaign_id)
        if campaign is None:
            raise ValueError(f"Campaign {campaign_id} not found after counter increment")
        return campaign

    async def create(self, data: dict) -> Campaign:
        campaign = Campaign(**data)
        await self.add(campaign)
        logger.debug("Created campaign id=%s name=%s", campaign.id, campaign.name)
        return campaign

    async def update(self, campaign: Campaign, data: dict) -> Campaign:
        for key, value in data.items():
            setattr(campaign, key, value)
        await self.db.flush()
        logger.debug("Updated campaign id=%s fields=%s", campaign.id, list(data))
        return campaign

    async def _count(self, filter_clause: ColumnElement[bool]) -> int:
        stmt = select(func.count()).select_from(Campaign).where(filter_clause)
        result = await self.db.execute(stmt)
        return result.scalar_one()
