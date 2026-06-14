import logging

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.campaign_repository import CampaignRepository
from app.repositories.customer_repository import CustomerRepository
from app.repositories.order_repository import OrderRepository
from app.schemas.analytics import ChurnDistribution, DashboardStatsResponse, RecentCampaignSummary
from app.utils.constants import CHURN_RISK_LEVELS

logger = logging.getLogger(__name__)

RECENT_CAMPAIGNS_LIMIT = 5


class AnalyticsService:
    def __init__(
        self,
        db: AsyncSession,
        customer_repo: CustomerRepository,
        order_repo: OrderRepository,
        campaign_repo: CampaignRepository,
    ) -> None:
        self.db = db
        self.customer_repo = customer_repo
        self.order_repo = order_repo
        self.campaign_repo = campaign_repo

    async def get_dashboard_stats(self) -> DashboardStatsResponse:
        """TDD §5.6 / §11.1: aggregate top-line stats for the dashboard."""
        total_customers = await self.customer_repo.count_all()
        total_orders = await self.order_repo.count_all()
        total_campaigns = await self.campaign_repo.count_all()

        total_revenue = await self.order_repo.sum_total_amount()
        average_order_value = (total_revenue / total_orders) if total_orders else 0

        churn_counts = await self.customer_repo.count_by_churn_risk()
        churn_distribution = ChurnDistribution(**{level: churn_counts.get(level, 0) for level in CHURN_RISK_LEVELS})

        recent_campaigns = await self.campaign_repo.get_recent(limit=RECENT_CAMPAIGNS_LIMIT)

        return DashboardStatsResponse(
            total_customers=total_customers,
            total_orders=total_orders,
            average_order_value=float(average_order_value),
            total_campaigns=total_campaigns,
            total_revenue=float(total_revenue),
            churn_distribution=churn_distribution,
            recent_campaigns=[
                RecentCampaignSummary(
                    id=campaign.id,
                    name=campaign.name,
                    channel=campaign.channel,
                    status=campaign.status,
                    sent_at=campaign.sent_at,
                )
                for campaign in recent_campaigns
            ],
            ai_insight=self._build_ai_insight(total_customers, churn_distribution),
        )

    @staticmethod
    def _build_ai_insight(total_customers: int, churn_distribution: ChurnDistribution) -> str:
        """Rule-based placeholder insight. The Groq-backed recommendation agent
        (a later phase) will replace this with a generated suggestion."""
        if total_customers == 0:
            return "No customer data yet. Add customers and orders to start seeing insights."
        if churn_distribution.high > 0:
            return (
                f"{churn_distribution.high} customer(s) are at high churn risk. "
                "Consider launching a win-back campaign targeting this segment."
            )
        if churn_distribution.medium > 0:
            return (
                f"{churn_distribution.medium} customer(s) are at medium churn risk. "
                "Engage them with a personalized offer to improve retention."
            )
        return "Customer health looks strong across the board. Keep up the engagement cadence."
