"""Pure functions implementing the customer health score (TDD §12) and churn
risk (TDD §13) algorithms. Kept free of I/O so they're easy to reason about
and reuse from CustomerService.
"""

from collections.abc import Sequence
from decimal import Decimal

from app.utils.constants import (
    CHURN_HEALTH_SCORE_HIGH_RISK_MAX,
    CHURN_HEALTH_SCORE_LOW_RISK_MIN,
    CHURN_RECENCY_HIGH_RISK_MIN_DAYS,
    CHURN_RECENCY_LOW_RISK_MAX_DAYS,
    ENGAGEMENT_NEVER_RECEIVED_SCORE,
    ENGAGEMENT_STATUS_SCORES,
    FREQUENCY_SCORE_BREAKPOINTS,
    HEALTH_SCORE_WEIGHTS,
    MONETARY_PERCENTILE_TIERS,
    RECENCY_SCORE_BREAKPOINTS,
)


def _interpolate(x: float, breakpoints: tuple[tuple[float, float], ...]) -> float:
    """Piecewise-linear interpolation across `breakpoints`, clamped at the ends."""
    if x <= breakpoints[0][0]:
        return breakpoints[0][1]
    if x >= breakpoints[-1][0]:
        return breakpoints[-1][1]
    for (x0, y0), (x1, y1) in zip(breakpoints, breakpoints[1:]):
        if x0 <= x <= x1:
            ratio = (x - x0) / (x1 - x0)
            return y0 + ratio * (y1 - y0)
    return breakpoints[-1][1]


def recency_score(days_since_last_order: float | None) -> float:
    """TDD §12.2 Recency factor. A customer who has never ordered gets the
    floor score (treated as "120+ days")."""
    if days_since_last_order is None:
        return RECENCY_SCORE_BREAKPOINTS[-1][1]
    return _interpolate(days_since_last_order, RECENCY_SCORE_BREAKPOINTS)


def frequency_score(order_count: int) -> float:
    """TDD §12.2 Frequency factor."""
    return _interpolate(order_count, FREQUENCY_SCORE_BREAKPOINTS)


def monetary_score(total_spend: Decimal, population_spends: Sequence[Decimal]) -> float:
    """TDD §12.2 Monetary factor: percentile rank of `total_spend` within
    `population_spends`, mapped to a tiered score."""
    if not population_spends:
        return MONETARY_PERCENTILE_TIERS[-1][1]

    count_below = sum(1 for spend in population_spends if spend < total_spend)
    percentile = (count_below / len(population_spends)) * 100

    for threshold, score in MONETARY_PERCENTILE_TIERS:
        if percentile >= threshold:
            return score
    return MONETARY_PERCENTILE_TIERS[-1][1]


def engagement_score(recent_statuses: Sequence[str]) -> float:
    """TDD §12.2 Engagement factor: best status across the customer's most
    recent communication logs. A customer with no communication history gets
    the neutral "never received" score."""
    if not recent_statuses:
        return ENGAGEMENT_NEVER_RECEIVED_SCORE
    return max(ENGAGEMENT_STATUS_SCORES.get(status, ENGAGEMENT_NEVER_RECEIVED_SCORE) for status in recent_statuses)


def compute_health_score(
    *,
    days_since_last_order: float | None,
    order_count: int,
    total_spend: Decimal,
    population_spends: Sequence[Decimal],
    recent_statuses: Sequence[str],
) -> int:
    """TDD §12.3 weighted formula, rounded to the nearest integer."""
    r = recency_score(days_since_last_order)
    f = frequency_score(order_count)
    m = monetary_score(total_spend, population_spends)
    e = engagement_score(recent_statuses)

    score = (
        r * HEALTH_SCORE_WEIGHTS["recency"]
        + f * HEALTH_SCORE_WEIGHTS["frequency"]
        + m * HEALTH_SCORE_WEIGHTS["monetary"]
        + e * HEALTH_SCORE_WEIGHTS["engagement"]
    )
    return round(score)


def compute_churn_risk(*, health_score: int, days_since_last_order: float | None) -> str:
    """TDD §13.3 decision logic. A customer who has never ordered is treated
    as exceeding the high-risk recency threshold."""
    days = days_since_last_order if days_since_last_order is not None else CHURN_RECENCY_HIGH_RISK_MIN_DAYS + 1

    if health_score >= CHURN_HEALTH_SCORE_LOW_RISK_MIN and days < CHURN_RECENCY_LOW_RISK_MAX_DAYS:
        return "low"
    if health_score < CHURN_HEALTH_SCORE_HIGH_RISK_MAX or days > CHURN_RECENCY_HIGH_RISK_MIN_DAYS:
        return "high"
    return "medium"
