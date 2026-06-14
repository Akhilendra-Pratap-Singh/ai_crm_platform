from fastapi import APIRouter

from app.api.deps import CampaignAgentDep, RecommendationAgentDep
from app.schemas.copilot import (
    DraftMessageRequest,
    DraftMessageResponse,
    RecommendChannelRequest,
    RecommendChannelResponse,
)

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/draft-message", response_model=DraftMessageResponse, summary="Draft a campaign message")
async def draft_message(data: DraftMessageRequest, agent: CampaignAgentDep) -> DraftMessageResponse:
    return await agent.draft_message(data)


@router.post("/recommend-channel", response_model=RecommendChannelResponse, summary="Recommend an outreach channel")
async def recommend_channel(data: RecommendChannelRequest, agent: RecommendationAgentDep) -> RecommendChannelResponse:
    return await agent.recommend_channel(data.segment_id, data.goal)
