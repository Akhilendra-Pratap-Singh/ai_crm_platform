import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.campaign import Campaign
    from app.models.customer import Customer


class CommunicationLog(BaseModel):
    __tablename__ = "communication_logs"

    campaign_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False
    )
    customer_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("customers.id"), nullable=False)
    channel: Mapped[str] = mapped_column(String(20), nullable=False)

    # Forward-only lifecycle: pending -> sent -> delivered -> opened -> read -> clicked
    # (or pending -> sent -> failed)
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="pending")

    personalized_message: Mapped[str | None] = mapped_column(Text)

    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    delivered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    failed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    opened_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    read_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    clicked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    failure_reason: Mapped[str | None] = mapped_column(String(255))

    campaign: Mapped["Campaign"] = relationship(back_populates="communication_logs")
    customer: Mapped["Customer"] = relationship(back_populates="communication_logs")

    __table_args__ = (
        CheckConstraint(
            "status IN ('pending','sent','delivered','failed','opened','read','clicked')",
            name="ck_commlogs_status",
        ),
        Index("idx_commlogs_campaign_id", "campaign_id"),
        Index("idx_commlogs_customer_id", "customer_id"),
        Index("idx_commlogs_status", "status"),
        UniqueConstraint("campaign_id", "customer_id", name="uq_commlogs_campaign_customer"),
    )
