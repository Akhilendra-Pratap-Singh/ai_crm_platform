import uuid
from datetime import datetime

from app.schemas.common import CamelModel


class ChurnDistribution(CamelModel):
    low: int
    medium: int
    high: int


class RecentCampaignSummary(CamelModel):
    id: uuid.UUID
    name: str
    channel: str
    status: str
    sent_at: datetime | None = None


class DashboardStatsResponse(CamelModel):
    total_customers: int
    total_orders: int
    average_order_value: float
    total_campaigns: int
    total_revenue: float
    churn_distribution: ChurnDistribution
    recent_campaigns: list[RecentCampaignSummary]
    ai_insight: str
