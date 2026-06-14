"""TDD §7.2: translates a natural-language audience description into
structured, Pydantic-validated `SegmentRules`."""

import json
import logging

from app.ai.groq_client import GroqClient
from app.ai.prompts import SEGMENTATION_PROMPT
from app.schemas.segment import SegmentRules

logger = logging.getLogger(__name__)

SEGMENTATION_TEMPERATURE = 0.1
SEGMENTATION_MAX_TOKENS = 500


class SegmentationAgent:
    """Stage 1 -> 2 of the segmentation pipeline (TDD §7.1): natural language
    in, validated `SegmentRules` out."""

    def __init__(self, groq_client: GroqClient) -> None:
        self.groq_client = groq_client

    async def generate_rules(self, description: str) -> SegmentRules:
        messages = [
            {"role": "system", "content": SEGMENTATION_PROMPT},
            {"role": "user", "content": description},
        ]
        response = await self.groq_client.chat(
            messages,
            temperature=SEGMENTATION_TEMPERATURE,
            max_tokens=SEGMENTATION_MAX_TOKENS,
            response_format={"type": "json_object"},
        )

        try:
            payload = json.loads(response.content or "{}")
            return SegmentRules.model_validate(payload)
        except (json.JSONDecodeError, ValueError) as exc:
            logger.warning("Failed to translate description into segment rules: %s", exc)
            raise ValueError(f"Could not translate '{description}' into segment rules: {exc}") from exc
