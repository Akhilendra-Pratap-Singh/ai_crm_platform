import uuid
from datetime import datetime
from typing import Literal

from pydantic import Field, model_validator

from app.schemas.common import CamelModel, PaginationMeta
from app.utils.constants import MESSAGE_BODY_MAX_LENGTH

Channel = Literal["whatsapp", "sms", "email", "rcs"]


class CampaignCreate(CamelModel):
    name: str = Field(min_length=1, max_length=255)
    segment_id: uuid.UUID
    channel: Channel
    message_body: str = Field(min_length=1, max_length=4096)
    subject: str | None = Field(default=None, max_length=255)
    send_immediately: bool

    @model_validator(mode="after")
    def validate_channel_constraints(self) -> "CampaignCreate":
        if self.channel == "email" and not self.subject:
            raise ValueError("subject is required when channel is 'email'")
        max_length = MESSAGE_BODY_MAX_LENGTH[self.channel]
        if len(self.message_body) > max_length:
            raise ValueError(f"messageBody exceeds max length of {max_length} characters for channel '{self.channel}'")
        return self


class CampaignResponse(CamelModel):
    id: uuid.UUID
    name: str
    segment_id: uuid.UUID
    channel: str
    status: str
    total_sent: int
    sent_at: datetime | None = None
    predicted_delivery_rate: float | None = None
    predicted_open_rate: float | None = None
    predicted_click_rate: float | None = None


class CampaignListItem(CamelModel):
    id: uuid.UUID
    name: str
    segment_name: str
    channel: str
    status: str
    total_sent: int
    total_delivered: int
    total_failed: int
    total_opened: int
    sent_at: datetime | None = None
    created_at: datetime


class CampaignListResponse(CamelModel):
    data: list[CampaignListItem]
    pagination: PaginationMeta


class CampaignDetailInfo(CamelModel):
    id: uuid.UUID
    name: str
    segment_id: uuid.UUID
    segment_name: str
    channel: str
    message_body: str
    subject: str | None = None
    status: str
    total_sent: int
    total_delivered: int
    total_failed: int
    total_opened: int
    total_read: int
    total_clicked: int
    ai_summary: str | None = None
    predicted_delivery_rate: float | None = None
    predicted_open_rate: float | None = None
    predicted_click_rate: float | None = None
    sent_at: datetime | None = None
    completed_at: datetime | None = None


class DeliveryFunnelStage(CamelModel):
    stage: str
    count: int
    percentage: float


class RecipientLog(CamelModel):
    customer_id: uuid.UUID
    customer_name: str
    customer_email: str
    status: str
    sent_at: datetime | None = None
    delivered_at: datetime | None = None
    opened_at: datetime | None = None
    read_at: datetime | None = None
    clicked_at: datetime | None = None
    failure_reason: str | None = None


class CampaignDetailResponse(CamelModel):
    campaign: CampaignDetailInfo
    delivery_funnel: list[DeliveryFunnelStage]
    recipients: list[RecipientLog]


# ---------------------------------------------------------------------------
# POST /api/campaigns/predict
#
# Added to close the gap in TDD §14: predictions need to be available before
# a campaign is created (the only creation endpoint also sends), so this
# endpoint computes them from segment + channel without persisting anything.
# ---------------------------------------------------------------------------


class CampaignPredictRequest(CamelModel):
    segment_id: uuid.UUID
    channel: Channel


class CampaignPredictResponse(CamelModel):
    predicted_delivery_rate: float
    predicted_open_rate: float
    predicted_click_rate: float


__all__ = [
    "Channel",
    "CampaignCreate",
    "CampaignDetailInfo",
    "CampaignDetailResponse",
    "CampaignListItem",
    "CampaignListResponse",
    "CampaignPredictRequest",
    "CampaignPredictResponse",
    "CampaignResponse",
    "DeliveryFunnelStage",
    "RecipientLog",
]
