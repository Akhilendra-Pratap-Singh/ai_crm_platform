import uuid
from typing import Any, Literal

from pydantic import Field, model_validator

from app.schemas.campaign import Channel
from app.schemas.common import CamelModel


class CopilotMessageHistory(CamelModel):
    role: Literal["user", "assistant"]
    content: str


class CopilotChatRequest(CamelModel):
    message: str = Field(min_length=1, max_length=2000)
    conversation_history: list[CopilotMessageHistory] = Field(default_factory=list)


class CopilotAction(CamelModel):
    type: Literal[
        "segment_preview",
        "segment_created",
        "campaign_draft",
        "campaign_created",
        "analytics_summary",
    ]
    data: dict[str, Any]


class CopilotChatResponse(CamelModel):
    reply: str
    actions: list[CopilotAction] = Field(default_factory=list)
    suggested_follow_ups: list[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# POST /api/ai/draft-message
#
# Added to give the manual campaign wizard's "AI Draft / Rewrite / Shorter /
# More Casual" buttons (PRD step 2) a REST contract independent of the
# free-form /api/copilot/chat conversation.
# ---------------------------------------------------------------------------


class DraftMessageRequest(CamelModel):
    channel: Channel
    goal: str = Field(min_length=1, max_length=500)
    segment_context: str = Field(min_length=1, max_length=2000)
    variant: Literal["draft", "rewrite", "shorter", "more_casual"] = "draft"
    existing_message: str | None = Field(default=None, max_length=10000)

    @model_validator(mode="after")
    def validate_existing_message_for_variant(self) -> "DraftMessageRequest":
        if self.variant != "draft" and not self.existing_message:
            raise ValueError("existingMessage is required when variant is not 'draft'")
        return self


class DraftMessageResponse(CamelModel):
    message_body: str
    subject: str | None = None


# ---------------------------------------------------------------------------
# POST /api/ai/recommend-channel
#
# Added to give the manual campaign wizard's channel-recommendation step
# (PRD step 2) a REST contract independent of /api/copilot/chat.
# ---------------------------------------------------------------------------


class RecommendChannelRequest(CamelModel):
    segment_id: uuid.UUID
    goal: str | None = Field(default=None, max_length=500)


class RecommendChannelResponse(CamelModel):
    recommended_channel: Channel
    reasoning: str
