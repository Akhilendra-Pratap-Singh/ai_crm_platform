"""initial schema

Revision ID: 0001
Revises:
Create Date: 2026-06-13

"""
from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "customers",
        sa.Column("id", postgresql.UUID(as_uuid=True), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("phone", sa.String(length=20), nullable=True),
        sa.Column("city", sa.String(length=100), nullable=True),
        sa.Column("total_spend", sa.Numeric(precision=12, scale=2), server_default="0", nullable=False),
        sa.Column("order_count", sa.Integer(), server_default="0", nullable=False),
        sa.Column("last_order_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column("avg_order_value", sa.Numeric(precision=12, scale=2), server_default="0", nullable=False),
        sa.Column("health_score", sa.Integer(), server_default="50", nullable=False),
        sa.Column("churn_risk", sa.String(length=10), server_default="medium", nullable=False),
        sa.CheckConstraint("health_score >= 0 AND health_score <= 100", name="ck_customers_health_score_range"),
        sa.CheckConstraint("churn_risk IN ('low','medium','high')", name="ck_customers_churn_risk"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("idx_customers_email", "customers", ["email"], unique=True)
    op.create_index("idx_customers_city", "customers", ["city"])
    op.create_index("idx_customers_total_spend", "customers", ["total_spend"])
    op.create_index("idx_customers_last_order_date", "customers", ["last_order_date"])
    op.create_index("idx_customers_health_score", "customers", ["health_score"])
    op.create_index("idx_customers_churn_risk", "customers", ["churn_risk"])

    op.create_table(
        "segments",
        sa.Column("id", postgresql.UUID(as_uuid=True), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("rules", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("audience_count", sa.Integer(), server_default="0", nullable=False),
        sa.Column("created_by", sa.String(length=20), server_default="manual", nullable=False),
        sa.CheckConstraint("created_by IN ('manual','ai')", name="ck_segments_created_by"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("idx_segments_created_at", "segments", ["created_at"])

    op.create_table(
        "orders",
        sa.Column("id", postgresql.UUID(as_uuid=True), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("customer_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("order_date", sa.DateTime(timezone=True), nullable=False),
        sa.Column("total_amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("items", postgresql.JSONB(astext_type=sa.Text()), server_default="[]", nullable=False),
        sa.CheckConstraint("total_amount > 0", name="ck_orders_total_amount_positive"),
        sa.ForeignKeyConstraint(["customer_id"], ["customers.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("idx_orders_customer_id", "orders", ["customer_id"])
    op.create_index("idx_orders_order_date", "orders", ["order_date"])

    op.create_table(
        "campaigns",
        sa.Column("id", postgresql.UUID(as_uuid=True), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("segment_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("channel", sa.String(length=20), nullable=False),
        sa.Column("message_body", sa.Text(), nullable=False),
        sa.Column("subject", sa.String(length=255), nullable=True),
        sa.Column("status", sa.String(length=20), server_default="draft", nullable=False),
        sa.Column("total_sent", sa.Integer(), server_default="0", nullable=False),
        sa.Column("total_delivered", sa.Integer(), server_default="0", nullable=False),
        sa.Column("total_failed", sa.Integer(), server_default="0", nullable=False),
        sa.Column("total_opened", sa.Integer(), server_default="0", nullable=False),
        sa.Column("total_read", sa.Integer(), server_default="0", nullable=False),
        sa.Column("total_clicked", sa.Integer(), server_default="0", nullable=False),
        sa.Column("ai_summary", sa.Text(), nullable=True),
        sa.Column("predicted_delivery_rate", sa.Numeric(precision=5, scale=2), nullable=True),
        sa.Column("predicted_open_rate", sa.Numeric(precision=5, scale=2), nullable=True),
        sa.Column("predicted_click_rate", sa.Numeric(precision=5, scale=2), nullable=True),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint("channel IN ('whatsapp','sms','email','rcs')", name="ck_campaigns_channel"),
        sa.CheckConstraint("status IN ('draft','sending','completed','failed')", name="ck_campaigns_status"),
        sa.ForeignKeyConstraint(["segment_id"], ["segments.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("idx_campaigns_segment_id", "campaigns", ["segment_id"])
    op.create_index("idx_campaigns_status", "campaigns", ["status"])
    op.create_index("idx_campaigns_sent_at", "campaigns", ["sent_at"])

    op.create_table(
        "communication_logs",
        sa.Column("id", postgresql.UUID(as_uuid=True), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("campaign_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("customer_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("channel", sa.String(length=20), nullable=False),
        sa.Column("status", sa.String(length=20), server_default="pending", nullable=False),
        sa.Column("personalized_message", sa.Text(), nullable=True),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("delivered_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("failed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("opened_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("read_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("clicked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("failure_reason", sa.String(length=255), nullable=True),
        sa.CheckConstraint(
            "status IN ('pending','sent','delivered','failed','opened','read','clicked')",
            name="ck_commlogs_status",
        ),
        sa.ForeignKeyConstraint(["campaign_id"], ["campaigns.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["customer_id"], ["customers.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("campaign_id", "customer_id", name="uq_commlogs_campaign_customer"),
    )
    op.create_index("idx_commlogs_campaign_id", "communication_logs", ["campaign_id"])
    op.create_index("idx_commlogs_customer_id", "communication_logs", ["customer_id"])
    op.create_index("idx_commlogs_status", "communication_logs", ["status"])


def downgrade() -> None:
    op.drop_table("communication_logs")
    op.drop_table("campaigns")
    op.drop_table("orders")
    op.drop_table("segments")
    op.drop_table("customers")
