from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, Index, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.communication_log import CommunicationLog
    from app.models.order import Order


class Customer(BaseModel):
    __tablename__ = "customers"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(20))
    city: Mapped[str | None] = mapped_column(String(100))

    # Denormalized purchase aggregates, recomputed on order ingest
    total_spend: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, server_default="0")
    order_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    last_order_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    avg_order_value: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, server_default="0")

    # Computed health/churn signals (TDD §12, §13)
    health_score: Mapped[int] = mapped_column(Integer, nullable=False, server_default="50")
    churn_risk: Mapped[str] = mapped_column(String(10), nullable=False, server_default="medium")

    orders: Mapped[list["Order"]] = relationship(
        back_populates="customer", cascade="all, delete-orphan", lazy="selectin"
    )
    communication_logs: Mapped[list["CommunicationLog"]] = relationship(
        back_populates="customer", cascade="all, delete-orphan", lazy="selectin"
    )

    __table_args__ = (
        CheckConstraint("health_score >= 0 AND health_score <= 100", name="ck_customers_health_score_range"),
        CheckConstraint("churn_risk IN ('low','medium','high')", name="ck_customers_churn_risk"),
        Index("idx_customers_email", "email", unique=True),
        Index("idx_customers_city", "city"),
        Index("idx_customers_total_spend", "total_spend"),
        Index("idx_customers_last_order_date", "last_order_date"),
        Index("idx_customers_health_score", "health_score"),
        Index("idx_customers_churn_risk", "churn_risk"),
    )
