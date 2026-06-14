"""GET /health for the Channel Service."""

from fastapi import APIRouter

from channel_service.schemas.common import HealthCheck

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthCheck)
async def health_check() -> HealthCheck:
    return HealthCheck()
