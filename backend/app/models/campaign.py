import uuid
from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Integer, Numeric, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.communication_log import CommunicationLog
    from app.models.segment import Segment


class Campaign(BaseModel):
    __tablename__ = "campaigns"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    segment_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("segments.id"), nullable=False)
    channel: Mapped[str] = mapped_column(String(20), nullable=False)
    message_body: Mapped[str] = mapped_column(Text, nullable=False)
    subject: Mapped[str | None] = mapped_column(String(255))

    # NOTE: 'sent' was dropped from the top-level campaign status enum -
    # 'sending' already represents the in-flight state, and the per-channel
    # 'sent' marker lives on communication_logs (set on dispatch).
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="draft")

    # Denormalized funnel counters, updated by receipt callbacks
    total_sent: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    total_delivered: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    total_failed: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    total_opened: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    total_read: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    total_clicked: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")

    ai_summary: Mapped[str | None] = mapped_column(Text)

    # Pre-send predictions (TDD §14)
    predicted_delivery_rate: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    predicted_open_rate: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    predicted_click_rate: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))

    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    segment: Mapped["Segment"] = relationship(back_populates="campaigns", lazy="selectin")
    communication_logs: Mapped[list["CommunicationLog"]] = relationship(
        back_populates="campaign", cascade="all, delete-orphan", lazy="selectin"
    )

    __table_args__ = (
        CheckConstraint("channel IN ('whatsapp','sms','email','rcs')", name="ck_campaigns_channel"),
        CheckConstraint("status IN ('draft','sending','completed','failed')", name="ck_campaigns_status"),
        Index("idx_campaigns_segment_id", "segment_id"),
        Index("idx_campaigns_status", "status"),
        Index("idx_campaigns_sent_at", "sent_at"),
    )
