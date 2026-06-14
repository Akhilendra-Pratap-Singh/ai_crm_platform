"""TDD §6: generates campaign message content (body, subject, CTA) for a
given channel and goal."""

import json
import logging

from app.ai.groq_client import GroqClient
from app.ai.prompts import MESSAGE_DRAFT_PROMPT
from app.schemas.copilot import DraftMessageRequest, DraftMessageResponse
from app.utils.constants import MESSAGE_BODY_MAX_LENGTH

logger = logging.getLogger(__name__)

DRAFT_TEMPERATURE = 0.7
DRAFT_MAX_TOKENS = 600

_VARIANT_INSTRUCTIONS: dict[str, str] = {
    "draft": "Write a new message from scratch.",
    "rewrite": "Rewrite the existing message while keeping its intent and CTA.",
    "shorter": "Rewrite the existing message to be noticeably shorter, keeping the core message and CTA.",
    "more_casual": "Rewrite the existing message in a warmer, more casual tone, keeping the core message and CTA.",
}


class CampaignAgent:
    """Drafts (or revises) campaign messages for POST /api/ai/draft-message."""

    def __init__(self, groq_client: GroqClient) -> None:
        self.groq_client = groq_client

    async def draft_message(self, request: DraftMessageRequest) -> DraftMessageResponse:
        max_length = MESSAGE_BODY_MAX_LENGTH[request.channel]
        messages = [
            {"role": "system", "content": MESSAGE_DRAFT_PROMPT},
            {"role": "user", "content": _build_user_prompt(request, max_length)},
        ]
        response = await self.groq_client.chat(
            messages,
            temperature=DRAFT_TEMPERATURE,
            max_tokens=DRAFT_MAX_TOKENS,
            response_format={"type": "json_object"},
        )

        try:
            payload = json.loads(response.content or "{}")
        except json.JSONDecodeError as exc:
            logger.warning("Failed to parse draft-message response: %s", exc)
            raise ValueError(f"Could not generate a {request.channel} message: {exc}") from exc

        message_body = str(payload.get("messageBody", "")).strip()
        if len(message_body) > max_length:
            message_body = message_body[:max_length].rstrip()

        subject = payload.get("subject")
        if request.channel != "email" or subject is None:
            subject = None
        else:
            subject = str(subject).strip() or None

        return DraftMessageResponse(message_body=message_body, subject=subject)


def _build_user_prompt(request: DraftMessageRequest, max_length: int) -> str:
    lines = [
        f"Channel: {request.channel}",
        f"Maximum message length: {max_length} characters",
        f"Campaign goal: {request.goal}",
        f"Target audience: {request.segment_context}",
        f"Task: {_VARIANT_INSTRUCTIONS[request.variant]}",
    ]
    if request.existing_message:
        lines.append(f"Existing message:\n{request.existing_message}")
    return "\n".join(lines)
