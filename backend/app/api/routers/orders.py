import uuid

from fastapi import APIRouter, Query, status

from app.api.deps import OrderServiceDep
from app.api.pagination import build_pagination_meta
from app.schemas.order import OrderCreate, OrderListResponse, OrderResponse, OrderUpdate

router = APIRouter(prefix="/orders", tags=["orders"])


@router.get("", response_model=OrderListResponse, summary="List orders")
async def list_orders(
    service: OrderServiceDep,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    customer_id: uuid.UUID | None = Query(None),
) -> OrderListResponse:
    orders, total = await service.list_orders(page=page, limit=limit, customer_id=customer_id)
    return OrderListResponse(
        data=[OrderResponse.model_validate(order) for order in orders],
        pagination=build_pagination_meta(page=page, limit=limit, total=total),
    )


@router.get("/{order_id}", response_model=OrderResponse, summary="Get order detail")
async def get_order(order_id: uuid.UUID, service: OrderServiceDep) -> OrderResponse:
    order = await service.get_order(order_id)
    return OrderResponse.model_validate(order)


@router.post("", response_model=OrderResponse, status_code=status.HTTP_201_CREATED, summary="Ingest a new order")
async def create_order(data: OrderCreate, service: OrderServiceDep) -> OrderResponse:
    """TDD §5.2: ingest an order, then recompute the owning customer's
    purchase aggregates and health score/churn risk."""
    order = await service.create_order(data)
    return OrderResponse.model_validate(order)


@router.patch("/{order_id}", response_model=OrderResponse, summary="Update an order")
async def update_order(order_id: uuid.UUID, data: OrderUpdate, service: OrderServiceDep) -> OrderResponse:
    order = await service.update_order(order_id, data)
    return OrderResponse.model_validate(order)


@router.delete("/{order_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete an order")
async def delete_order(order_id: uuid.UUID, service: OrderServiceDep) -> None:
    await service.delete_order(order_id)
