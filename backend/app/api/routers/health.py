from fastapi import APIRouter
from sqlalchemy import text

from app.api.deps import DbSession
from app.schemas.common import HealthCheck

router = APIRouter(prefix="/health", tags=["health"])


@router.get("", response_model=HealthCheck, summary="Health check")
async def health_check(db: DbSession) -> HealthCheck:
    """Used as the Render health-check path - verifies the API can reach the database."""
    await db.execute(text("SELECT 1"))
    return HealthCheck(status="ok")
