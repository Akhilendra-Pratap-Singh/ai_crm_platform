"""POST /send - queue a simulated message delivery (Phase 5 spec)."""

from fastapi import APIRouter, status

from channel_service.models.delivery import DeliveryJob
from channel_service.schemas.send import SendRequest, SendResponse
from channel_service.services.simulator import schedule_delivery

router = APIRouter(tags=["send"])


@router.post("/send", response_model=SendResponse, status_code=status.HTTP_202_ACCEPTED)
async def send_message(payload: SendRequest) -> SendResponse:
    """Accept a message for delivery and simulate it asynchronously.

    Returns immediately with 202 Accepted; delivery progress (delivered,
    opened, read, clicked, or failed) is reported asynchronously via
    callbacks to the CRM's `POST /api/receipts`.
    """
    job = DeliveryJob(
        campaign_id=payload.campaign_id,
        communication_log_id=payload.communication_log_id,
        customer_id=payload.customer_id,
        channel=payload.channel,
        recipient=payload.recipient,
        message=payload.message,
    )
    schedule_delivery(job)
    return SendResponse(communication_log_id=payload.communication_log_id, status="queued")
