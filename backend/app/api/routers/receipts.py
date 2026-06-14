from fastapi import APIRouter

from app.api.deps import CampaignServiceDep
from app.schemas.receipt import ReceiptCallback, ReceiptResponse

router = APIRouter(prefix="/receipts", tags=["receipts"])


@router.post("", response_model=ReceiptResponse, summary="Receive a delivery status callback")
async def receive_receipt(data: ReceiptCallback, service: CampaignServiceDep) -> ReceiptResponse:
    """TDD §5.5: idempotent, forward-only delivery status update from the
    Channel Service."""
    return await service.process_receipt(data)
