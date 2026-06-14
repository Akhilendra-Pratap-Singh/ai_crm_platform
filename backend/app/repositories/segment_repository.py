import logging
from collections.abc import Sequence

from sqlalchemy import select

from app.models.segment import Segment
from app.repositories.base import BaseRepository

logger = logging.getLogger(__name__)


class SegmentRepository(BaseRepository[Segment]):
    model = Segment

    async def list_all(self) -> Sequence[Segment]:
        stmt = select(Segment).order_by(Segment.created_at.desc())
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def create(self, data: dict) -> Segment:
        segment = Segment(**data)
        await self.add(segment)
        logger.debug("Created segment id=%s name=%s", segment.id, segment.name)
        return segment
