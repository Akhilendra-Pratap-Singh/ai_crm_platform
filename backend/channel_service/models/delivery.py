"""Internal representation of a single simulated delivery (TDD §8.3)."""

import uuid
from dataclasses import dataclass


@dataclass(frozen=True)
class DeliveryJob:
    campaign_id: uuid.UUID
    communication_log_id: uuid.UUID
    customer_id: uuid.UUID
    channel: str
    recipient: str
    message: str
