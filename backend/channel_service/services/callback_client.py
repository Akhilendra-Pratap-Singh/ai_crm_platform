"""POSTs delivery receipts to the CRM, with retry + dead-letter handling (TDD §8.6)."""

import asyncio
import sys

import httpx

from channel_service.config import settings
from channel_service.schemas.receipt import ReceiptCallback

# TDD §8.6: retry with 1s, 2s, 4s backoff (3 retries, 4 attempts total).
RETRY_DELAYS_SECONDS: tuple[float, ...] = (0.0, 1.0, 2.0, 4.0)


async def send_receipt(receipt: ReceiptCallback) -> bool:
    """POST a receipt to the CRM, retrying on failure.

    Returns True if the CRM accepted the receipt (2xx), False if all
    attempts were exhausted - in which case the receipt is dead-lettered.
    """
    payload = receipt.model_dump(mode="json", by_alias=True)

    async with httpx.AsyncClient(timeout=10.0) as client:
        for delay in RETRY_DELAYS_SECONDS:
            if delay:
                await asyncio.sleep(delay * settings.simulation_time_scale)
            try:
                response = await client.post(settings.crm_callback_url, json=payload)
                if response.is_success:
                    return True
            except httpx.HTTPError:
                pass

    _dead_letter(receipt)
    return False


def _dead_letter(receipt: ReceiptCallback) -> None:
    print(
        f"[channel_service] DEAD LETTER: failed to deliver receipt after "
        f"{len(RETRY_DELAYS_SECONDS)} attempts: "
        f"{receipt.model_dump(mode='json', by_alias=True)}",
        file=sys.stderr,
    )
