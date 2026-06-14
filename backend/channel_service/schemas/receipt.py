"""Receipt callback schema POSTed to the CRM's `/api/receipts` (TDD §8.5)."""

import uuid
from datetime import datetime
from typing import Literal, Optional

from pydantic import Field

from channel_service.schemas.common import CamelModel

ReceiptStatus = Literal["delivered", "failed", "opened", "read", "clicked"]


class ReceiptMetadata(CamelModel):
    failure_reason: Optional[str] = None


class ReceiptCallback(CamelModel):
    communication_log_id: uuid.UUID
    campaign_id: uuid.UUID
    status: ReceiptStatus
    timestamp: datetime
    metadata: ReceiptMetadata = Field(default_factory=ReceiptMetadata)
