from typing import TYPE_CHECKING, Any

from sqlalchemy import CheckConstraint, Index, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.campaign import Campaign


class Segment(BaseModel):
    __tablename__ = "segments"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)

    # {"logic": "AND", "conditions": [{"field": ..., "operator": ..., "value": ...}]}
    rules: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)

    audience_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    created_by: Mapped[str] = mapped_column(String(20), nullable=False, server_default="manual")

    campaigns: Mapped[list["Campaign"]] = relationship(back_populates="segment", lazy="selectin")

    __table_args__ = (
        CheckConstraint("created_by IN ('manual','ai')", name="ck_segments_created_by"),
        Index("idx_segments_created_at", "created_at"),
    )
