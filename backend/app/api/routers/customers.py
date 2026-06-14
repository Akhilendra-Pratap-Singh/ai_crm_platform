import uuid

from fastapi import APIRouter, Query, status

from app.api.deps import CustomerServiceDep
from app.api.pagination import build_pagination_meta
from app.schemas.customer import (
    CustomerCreate,
    CustomerDetailResponse,
    CustomerListResponse,
    CustomerResponse,
    CustomerUpdate,
)

router = APIRouter(prefix="/customers", tags=["customers"])


@router.get("", response_model=CustomerListResponse, summary="List customers")
async def list_customers(
    service: CustomerServiceDep,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    search: str | None = Query(None, max_length=255),
    sort_by: str = Query("created_at"),
    sort_order: str = Query("desc"),
    city: str | None = Query(None),
    churn_risk: str | None = Query(None),
) -> CustomerListResponse:
    customers, total = await service.list_customers(
        page=page,
        limit=limit,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order,
        city=city,
        churn_risk=churn_risk,
    )
    return CustomerListResponse(
        data=[CustomerResponse.model_validate(customer) for customer in customers],
        pagination=build_pagination_meta(page=page, limit=limit, total=total),
    )


@router.get("/{customer_id}", response_model=CustomerDetailResponse, summary="Get customer detail")
async def get_customer(customer_id: uuid.UUID, service: CustomerServiceDep) -> CustomerDetailResponse:
    return await service.get_customer_detail(customer_id)


@router.post(
    "", response_model=CustomerResponse, status_code=status.HTTP_201_CREATED, summary="Create a customer"
)
async def create_customer(data: CustomerCreate, service: CustomerServiceDep) -> CustomerResponse:
    customer = await service.create_customer(data.model_dump(by_alias=False))
    return CustomerResponse.model_validate(customer)


@router.patch("/{customer_id}", response_model=CustomerResponse, summary="Update a customer")
async def update_customer(
    customer_id: uuid.UUID, data: CustomerUpdate, service: CustomerServiceDep
) -> CustomerResponse:
    customer = await service.update_customer(customer_id, data.model_dump(by_alias=False, exclude_unset=True))
    return CustomerResponse.model_validate(customer)


@router.delete("/{customer_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a customer")
async def delete_customer(customer_id: uuid.UUID, service: CustomerServiceDep) -> None:
    await service.delete_customer(customer_id)
