"""TDD §6: recommends the best outreach channel for a segment, with reasoning."""

import json
import logging
import uuid

from app.ai.groq_client import GroqClient
from app.ai.prompts import RECOMMENDATION_PROMPT
from app.schemas.copilot import RecommendChannelResponse
from app.schemas.segment import SegmentRules
from app.services.segment_service import SegmentService
from app.utils.constants import CHANNELS

logger = logging.getLogger(__name__)

RECOMMENDATION_TEMPERATURE = 0.3
RECOMMENDATION_MAX_TOKENS = 400
_FALLBACK_CHANNEL = "email"
_FALLBACK_REASONING = (
    "Defaulted to email: it suits broad audiences and longer-form content "
    "when no stronger channel signal is available."
)


class RecommendationAgent:
    """Recommends a channel (whatsapp/sms/email/rcs) for a segment, for
    POST /api/ai/recommend-channel."""

    def __init__(self, groq_client: GroqClient, segment_service: SegmentService) -> None:
        self.groq_client = groq_client
        self.segment_service = segment_service

    async def recommend_channel(self, segment_id: uuid.UUID, goal: str | None = None) -> RecommendChannelResponse:
        segment = await self.segment_service.get_segment(segment_id)
        rules = SegmentRules.model_validate(segment.rules)
        avg_health_score = await self.segment_service.get_average_health_score_for_segment(segment_id)

        messages = [
            {"role": "system", "content": RECOMMENDATION_PROMPT},
            {"role": "user", "content": _build_user_prompt(segment.name, segment.audience_count, avg_health_score, rules, goal)},
        ]
        response = await self.groq_client.chat(
            messages,
            temperature=RECOMMENDATION_TEMPERATURE,
            max_tokens=RECOMMENDATION_MAX_TOKENS,
            response_format={"type": "json_object"},
        )

        try:
            payload = json.loads(response.content or "{}")
        except json.JSONDecodeError as exc:
            logger.warning("Failed to parse recommend-channel response: %s", exc)
            return RecommendChannelResponse(recommended_channel=_FALLBACK_CHANNEL, reasoning=_FALLBACK_REASONING)

        channel = payload.get("recommendedChannel")
        reasoning = str(payload.get("reasoning") or "").strip()

        if channel not in CHANNELS:
            channel = _FALLBACK_CHANNEL
        if not reasoning:
            reasoning = _FALLBACK_REASONING

        return RecommendChannelResponse(recommended_channel=channel, reasoning=reasoning)


def _build_user_prompt(
    segment_name: str, audience_count: int, avg_health_score: float, rules: SegmentRules, goal: str | None
) -> str:
    lines = [
        f"Segment name: {segment_name}",
        f"Audience size: {audience_count}",
        f"Average customer health score (0-100): {avg_health_score:.1f}",
        f"Segment rules: {json.dumps(rules.model_dump(by_alias=True))}",
    ]
    if goal:
        lines.append(f"Campaign goal: {goal}")
    return "\n".join(lines)
