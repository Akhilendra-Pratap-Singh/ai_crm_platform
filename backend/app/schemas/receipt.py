import uuid
from datetime import datetime
from typing import Literal

from pydantic import model_validator

from app.schemas.common import CamelModel


class ReceiptMetadata(CamelModel):
    failure_reason: str | None = None


class ReceiptCallback(CamelModel):
    communication_log_id: uuid.UUID
    campaign_id: uuid.UUID
    status: Literal["delivered", "failed", "opened", "read", "clicked"]
    timestamp: datetime
    metadata: ReceiptMetadata = ReceiptMetadata()

    @model_validator(mode="after")
    def validate_failure_reason(self) -> "ReceiptCallback":
        if self.status == "failed" and not self.metadata.failure_reason:
            raise ValueError("metadata.failureReason is required when status is 'failed'")
        return self


class ReceiptResponse(CamelModel):
    acknowledged: bool
    log_id: uuid.UUID
    previous_status: str
    new_status: str
