"""Segment rule engine (TDD §7.3): translates validated `SegmentRules` into a
SQLAlchemy boolean expression over `Customer` columns.
"""

from datetime import timedelta

from sqlalchemy import ColumnElement, and_, func, or_

from app.models.customer import Customer
from app.schemas.segment import SegmentCondition, SegmentRules
from app.services.exceptions import ValidationError

FIELD_COLUMNS: dict[str, ColumnElement] = {
    "name": Customer.name,
    "email": Customer.email,
    "city": Customer.city,
    "total_spend": Customer.total_spend,
    "order_count": Customer.order_count,
    "last_order_date": Customer.last_order_date,
    "avg_order_value": Customer.avg_order_value,
    "health_score": Customer.health_score,
    "churn_risk": Customer.churn_risk,
    "created_at": Customer.created_at,
}


def _build_condition(condition: SegmentCondition) -> ColumnElement[bool]:
    column = FIELD_COLUMNS[condition.field]
    operator = condition.operator
    value = condition.value

    if operator == "eq":
        return column == value
    if operator == "neq":
        return column != value
    if operator == "gt":
        return column > value
    if operator == "gte":
        return column >= value
    if operator == "lt":
        return column < value
    if operator == "lte":
        return column <= value
    if operator == "contains":
        return column.ilike(f"%{value}%")
    if operator == "within_days":
        return column >= func.now() - timedelta(days=float(value))
    if operator == "not_within_days":
        return column < func.now() - timedelta(days=float(value))

    # Unreachable while SegmentCondition's field/operator whitelist (SEGMENT_FIELDS)
    # stays in sync with the branches above - kept as a defensive guard.
    raise ValidationError(f"Unsupported operator '{operator}' for field '{condition.field}'")


def build_customer_filter(rules: SegmentRules) -> ColumnElement[bool]:
    """Translate validated `SegmentRules` into a SQLAlchemy boolean expression
    over `Customer` columns, combining conditions with AND/OR (TDD §7.3)."""
    conditions = [_build_condition(condition) for condition in rules.conditions]
    return and_(*conditions) if rules.logic == "AND" else or_(*conditions)
