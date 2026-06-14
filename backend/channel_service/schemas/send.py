"""Request/response schemas for POST /send (Phase 5 spec)."""

import uuid

from pydantic import field_validator

from channel_service.models.probability import CHANNELS
from channel_service.schemas.common import CamelModel


class SendRequest(CamelModel):
    campaign_id: uuid.UUID
    communication_log_id: uuid.UUID
    customer_id: uuid.UUID
    channel: str
    recipient: str
    message: str

    @field_validator("channel")
    @classmethod
    def validate_channel(cls, value: str) -> str:
        normalized = value.strip().lower()
        if normalized not in CHANNELS:
            allowed = ", ".join(CHANNELS)
            raise ValueError(f"channel must be one of: {allowed}")
        return normalized

    @field_validator("recipient", "message")
    @classmethod
    def validate_non_empty(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("must not be empty")
        return value


class SendResponse(CamelModel):
    communication_log_id: uuid.UUID
    status: str = "queued"
