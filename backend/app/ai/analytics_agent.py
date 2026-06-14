"""TDD §6: turns raw dashboard stats into a plain-English business insight."""

import logging

from app.ai.groq_client import GroqClient
from app.ai.prompts import ANALYTICS_SUMMARY_PROMPT
from app.schemas.analytics import DashboardStatsResponse

logger = logging.getLogger(__name__)

INSIGHT_TEMPERATURE = 0.5
INSIGHT_MAX_TOKENS = 300


class AnalyticsAgent:
    """Generates human-readable insights from `DashboardStatsResponse` data,
    used by the `get_analytics` AI tool."""

    def __init__(self, groq_client: GroqClient) -> None:
        self.groq_client = groq_client

    async def generate_insight(self, stats: DashboardStatsResponse) -> str:
        messages = [
            {"role": "system", "content": ANALYTICS_SUMMARY_PROMPT},
            {"role": "user", "content": _format_stats(stats)},
        ]
        response = await self.groq_client.chat(messages, temperature=INSIGHT_TEMPERATURE, max_tokens=INSIGHT_MAX_TOKENS)
        return (response.content or "").strip() or stats.ai_insight


def _format_stats(stats: DashboardStatsResponse) -> str:
    churn = stats.churn_distribution
    lines = [
        f"Total customers: {stats.total_customers}",
        f"Total orders: {stats.total_orders}",
        f"Average order value: {stats.average_order_value:.2f}",
        f"Total campaigns: {stats.total_campaigns}",
        f"Total revenue: {stats.total_revenue:.2f}",
        f"Churn distribution: low={churn.low}, medium={churn.medium}, high={churn.high}",
    ]
    if stats.recent_campaigns:
        lines.append("Recent campaigns:")
        lines.extend(
            f"  - {campaign.name} ({campaign.channel}, status={campaign.status})"
            for campaign in stats.recent_campaigns
        )
    return "\n".join(lines)
