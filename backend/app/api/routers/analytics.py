from fastapi import APIRouter

from app.api.deps import AnalyticsServiceDep
from app.schemas.analytics import DashboardStatsResponse

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/dashboard", response_model=DashboardStatsResponse, summary="Get dashboard stats")
async def get_dashboard_stats(service: AnalyticsServiceDep) -> DashboardStatsResponse:
    return await service.get_dashboard_stats()
