import uuid

from fastapi import APIRouter, Query, status

from app.api.deps import CampaignServiceDep
from app.api.pagination import build_pagination_meta
from app.schemas.campaign import (
    CampaignCreate,
    CampaignDetailResponse,
    CampaignListResponse,
    CampaignPredictRequest,
    CampaignPredictResponse,
    CampaignResponse,
)

router = APIRouter(prefix="/campaigns", tags=["campaigns"])


@router.get("", response_model=CampaignListResponse, summary="List campaigns")
async def list_campaigns(
    service: CampaignServiceDep,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    status_filter: str | None = Query(None, alias="status"),
) -> CampaignListResponse:
    campaigns, total = await service.list_campaigns(page=page, limit=limit, status=status_filter)
    return CampaignListResponse(
        data=campaigns,
        pagination=build_pagination_meta(page=page, limit=limit, total=total),
    )


@router.get("/{campaign_id}", response_model=CampaignDetailResponse, summary="Get campaign detail")
async def get_campaign(campaign_id: uuid.UUID, service: CampaignServiceDep) -> CampaignDetailResponse:
    return await service.get_campaign_detail(campaign_id)


@router.post(
    "", response_model=CampaignResponse, status_code=status.HTTP_201_CREATED, summary="Create a campaign"
)
async def create_campaign(data: CampaignCreate, service: CampaignServiceDep) -> CampaignResponse:
    """TDD §5.4 / §1.2: validates the segment, stores AI predictions, and -
    if `sendImmediately` - dispatches the campaign to its segment's audience."""
    campaign = await service.create_campaign(data)
    return CampaignResponse.model_validate(campaign)


@router.post("/predict", response_model=CampaignPredictResponse, summary="Predict campaign performance")
async def predict_campaign(data: CampaignPredictRequest, service: CampaignServiceDep) -> CampaignPredictResponse:
    """TDD §14.3: base channel rates adjusted by the segment's average health score."""
    return await service.predict(data.segment_id, data.channel)
