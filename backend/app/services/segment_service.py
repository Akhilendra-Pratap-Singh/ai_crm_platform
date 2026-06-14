import logging
import uuid
from collections.abc import Sequence

from sqlalchemy import ColumnElement
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.segment import Segment
from app.repositories.customer_repository import CustomerRepository
from app.repositories.segment_repository import SegmentRepository
from app.schemas.segment import SegmentCreate, SegmentPreviewResponse, SegmentRules, SegmentSampleCustomer
from app.services.exceptions import NotFoundError
from app.services.segment_rules import build_customer_filter

logger = logging.getLogger(__name__)

PREVIEW_SAMPLE_SIZE = 5


class SegmentService:
    def __init__(self, db: AsyncSession, segment_repo: SegmentRepository, customer_repo: CustomerRepository) -> None:
        self.db = db
        self.segment_repo = segment_repo
        self.customer_repo = customer_repo

    async def get_segment(self, segment_id: uuid.UUID) -> Segment:
        segment = await self.segment_repo.get_by_id(segment_id)
        if segment is None:
            raise NotFoundError(f"Segment {segment_id} not found")
        return segment

    async def list_segments(self) -> Sequence[Segment]:
        return await self.segment_repo.list_all()

    async def preview_segment(self, rules: SegmentRules) -> SegmentPreviewResponse:
        """TDD §5.3 / §7.4: evaluate `rules` without persisting anything."""
        filter_clause = build_customer_filter(rules)
        audience_count = await self.customer_repo.count_with_filter(filter_clause)
        sample = await self.customer_repo.list_with_filter(filter_clause, limit=PREVIEW_SAMPLE_SIZE)

        return SegmentPreviewResponse(
            audience_count=audience_count,
            sample=[SegmentSampleCustomer.model_validate(customer) for customer in sample],
        )

    async def create_segment(self, data: SegmentCreate) -> Segment:
        filter_clause = build_customer_filter(data.rules)
        audience_count = await self.customer_repo.count_with_filter(filter_clause)

        segment = await self.segment_repo.create(
            {
                "name": data.name,
                "description": data.description,
                "rules": data.rules.model_dump(),
                "audience_count": audience_count,
                "created_by": data.created_by,
            }
        )
        await self.db.commit()
        logger.info("Created segment id=%s name=%s audience_count=%d", segment.id, segment.name, audience_count)
        return segment

    async def get_customer_ids_for_segment(self, segment_id: uuid.UUID) -> Sequence[uuid.UUID]:
        """Used by CampaignService to materialize the send list for a campaign."""
        filter_clause = await self._build_filter_for_segment(segment_id)
        return await self.customer_repo.list_ids_with_filter(filter_clause)

    async def get_average_health_score_for_segment(self, segment_id: uuid.UUID) -> float:
        """Used by CampaignService for the segment-health prediction modifier (TDD §14.3)."""
        filter_clause = await self._build_filter_for_segment(segment_id)
        return await self.customer_repo.average_health_score_with_filter(filter_clause)

    async def _build_filter_for_segment(self, segment_id: uuid.UUID) -> ColumnElement[bool]:
        segment = await self.get_segment(segment_id)
        rules = SegmentRules.model_validate(segment.rules)
        return build_customer_filter(rules)
