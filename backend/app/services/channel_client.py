"""HTTP client for handing outbound messages off to the Channel Service (TDD §8.2).

The Channel Service simulates delivery asynchronously and reports progress
back via `POST /api/receipts`; this client only needs to make the initial
`POST /send` and confirm it was accepted.
"""

import logging
import uuid

import httpx

from app.config import settings

logger = logging.getLogger(__name__)


async def send_message(
    *,
    campaign_id: uuid.UUID,
    communication_log_id: uuid.UUID,
    customer_id: uuid.UUID,
    channel: str,
    recipient: str,
    message: str,
) -> bool:
    """POST a single message to the Channel Service's `/send` endpoint.

    Returns True if the Channel Service accepted the message (2xx), False
    if the request failed or the Channel Service is unreachable.
    """
    payload = {
        "campaignId": str(campaign_id),
        "communicationLogId": str(communication_log_id),
        "customerId": str(customer_id),
        "channel": channel,
        "recipient": recipient,
        "message": message,
    }
    url = f"{settings.channel_service_url}/send"
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            return True
    except httpx.HTTPError:
        logger.exception(
            "Failed to dispatch communication_log_id=%s to Channel Service at %s",
            communication_log_id,
            url,
        )
        return False
