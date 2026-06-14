import uuid

from fastapi import APIRouter, status

from app.api.deps import SegmentServiceDep
from app.schemas.segment import (
    SegmentCreate,
    SegmentDetailResponse,
    SegmentListResponse,
    SegmentPreviewRequest,
    SegmentPreviewResponse,
    SegmentResponse,
)

router = APIRouter(prefix="/segments", tags=["segments"])


@router.get("", response_model=SegmentListResponse, summary="List segments")
async def list_segments(service: SegmentServiceDep) -> SegmentListResponse:
    segments = await service.list_segments()
    return SegmentListResponse(data=[SegmentResponse.model_validate(segment) for segment in segments])


@router.get("/{segment_id}", response_model=SegmentDetailResponse, summary="Get segment detail")
async def get_segment(segment_id: uuid.UUID, service: SegmentServiceDep) -> SegmentDetailResponse:
    segment = await service.get_segment(segment_id)
    return SegmentDetailResponse.model_validate(segment)


@router.post(
    "", response_model=SegmentDetailResponse, status_code=status.HTTP_201_CREATED, summary="Create a segment"
)
async def create_segment(data: SegmentCreate, service: SegmentServiceDep) -> SegmentDetailResponse:
    segment = await service.create_segment(data)
    return SegmentDetailResponse.model_validate(segment)


@router.post("/preview", response_model=SegmentPreviewResponse, summary="Preview a segment")
async def preview_segment(data: SegmentPreviewRequest, service: SegmentServiceDep) -> SegmentPreviewResponse:
    """TDD §5.3 / §7.4: evaluate the rules without persisting anything."""
    return await service.preview_segment(data.rules)
