import uuid
from datetime import datetime
from typing import Any, Literal

from pydantic import Field, field_validator, model_validator

from app.schemas.common import CamelModel
from app.utils.constants import SEGMENT_FIELDS


class SegmentCondition(CamelModel):
    field: str
    operator: str
    value: Any

    @model_validator(mode="after")
    def validate_field_and_operator(self) -> "SegmentCondition":
        allowed_operators = SEGMENT_FIELDS.get(self.field)
        if allowed_operators is None:
            raise ValueError(
                f"Unknown segment field '{self.field}'. Allowed fields: {', '.join(SEGMENT_FIELDS)}"
            )
        if self.operator not in allowed_operators:
            raise ValueError(
                f"Operator '{self.operator}' is not valid for field '{self.field}'. "
                f"Allowed operators: {', '.join(allowed_operators)}"
            )
        return self


class SegmentRules(CamelModel):
    logic: Literal["AND", "OR"]
    conditions: list[SegmentCondition]

    @field_validator("conditions")
    @classmethod
    def at_least_one_condition(cls, value: list[SegmentCondition]) -> list[SegmentCondition]:
        if not value:
            raise ValueError("conditions must contain at least 1 element")
        return value


class SegmentPreviewRequest(CamelModel):
    rules: SegmentRules


class SegmentSampleCustomer(CamelModel):
    id: uuid.UUID
    name: str
    total_spend: float
    last_order_date: datetime | None = None
    city: str | None = None


class SegmentPreviewResponse(CamelModel):
    audience_count: int
    sample: list[SegmentSampleCustomer]


class SegmentCreate(CamelModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = None
    rules: SegmentRules
    created_by: Literal["manual", "ai"] = "manual"


class SegmentResponse(CamelModel):
    id: uuid.UUID
    name: str
    description: str | None = None
    audience_count: int
    created_by: str
    created_at: datetime


class SegmentDetailResponse(SegmentResponse):
    rules: SegmentRules


class SegmentListResponse(CamelModel):
    data: list[SegmentResponse]
