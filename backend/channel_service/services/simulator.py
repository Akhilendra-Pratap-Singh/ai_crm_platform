"""Simulates async delivery cascades and reports receipts to the CRM (TDD §8.3)."""

import asyncio
import random
from datetime import datetime, timezone

from channel_service.config import settings
from channel_service.models.delivery import DeliveryJob
from channel_service.models.probability import (
    CHANNEL_PROBABILITY_PROFILES,
    DELAY_RANGES,
    FAILURE_REASONS,
)
from channel_service.schemas.receipt import ReceiptCallback, ReceiptMetadata
from channel_service.services.callback_client import send_receipt

# TDD §8.7: cap concurrent simulations regardless of how many /send calls land.
_semaphore = asyncio.Semaphore(settings.max_concurrent_simulations)

# Order of the delivery cascade (TDD §8.3).
STAGES: tuple[str, ...] = ("delivered", "opened", "read", "clicked")


def schedule_delivery(job: DeliveryJob) -> "asyncio.Task[None]":
    """Fire-and-forget the delivery simulation for `job`."""
    return asyncio.create_task(_run_simulation(job))


async def _run_simulation(job: DeliveryJob) -> None:
    async with _semaphore:
        await _simulate_cascade(job)


async def _simulate_cascade(job: DeliveryJob) -> None:
    profile = CHANNEL_PROBABILITY_PROFILES[job.channel]

    for stage in STAGES:
        low, high = DELAY_RANGES[stage]
        await asyncio.sleep(random.uniform(low, high) * settings.simulation_time_scale)

        if random.random() > profile[stage]:
            if stage == "delivered":
                await _report(job, "failed", failure_reason=_random_failure_reason(job.channel))
            return

        await _report(job, stage)


def _random_failure_reason(channel: str) -> str:
    return random.choice(FAILURE_REASONS[channel])


async def _report(job: DeliveryJob, status: str, failure_reason: str | None = None) -> None:
    receipt = ReceiptCallback(
        communication_log_id=job.communication_log_id,
        campaign_id=job.campaign_id,
        status=status,
        timestamp=datetime.now(timezone.utc),
        metadata=ReceiptMetadata(failure_reason=failure_reason),
    )
    await send_receipt(receipt)
