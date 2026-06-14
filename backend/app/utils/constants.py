"""Shared enums, whitelists, and tunable constants for the Reach CRM backend.

These values are referenced by both Pydantic schemas (validation) and the
service layer (segment rule engine, channel simulation, AI predictions), so
they live in one place to avoid drift between layers.
"""

# ---------------------------------------------------------------------------
# Channels
# ---------------------------------------------------------------------------

CHANNELS: tuple[str, ...] = ("whatsapp", "sms", "email", "rcs")

# Max message_body length per channel (TDD §5.4)
MESSAGE_BODY_MAX_LENGTH: dict[str, int] = {
    "whatsapp": 4096,
    "sms": 160,
    "email": 10000,
    "rcs": 1000,
}

# Per-channel failure reasons used by the Channel Service (TDD §8.4)
FAILURE_REASONS: dict[str, tuple[str, ...]] = {
    "whatsapp": ("phone_not_registered", "rate_limited", "template_rejected"),
    "sms": ("invalid_number", "carrier_blocked", "rate_limited"),
    "email": ("bounced", "spam_filtered", "invalid_address"),
    "rcs": ("device_not_supported", "carrier_not_supported", "timeout"),
}

# Per-channel cascade probabilities (TDD §8.4)
CHANNEL_PROBABILITY_PROFILES: dict[str, dict[str, float]] = {
    "whatsapp": {"delivered": 0.92, "opened": 0.72, "read": 0.80, "clicked": 0.35},
    "sms": {"delivered": 0.88, "opened": 0.55, "read": 0.65, "clicked": 0.20},
    "email": {"delivered": 0.85, "opened": 0.35, "read": 0.50, "clicked": 0.25},
    "rcs": {"delivered": 0.80, "opened": 0.60, "read": 0.70, "clicked": 0.30},
}

# Base rates for pre-send campaign predictions (TDD §14.3)
CAMPAIGN_PREDICTION_BASE_RATES: dict[str, dict[str, float]] = {
    "whatsapp": {"delivery": 92, "open": 66, "click": 20},
    "sms": {"delivery": 88, "open": 48, "click": 8},
    "email": {"delivery": 85, "open": 30, "click": 6},
    "rcs": {"delivery": 80, "open": 48, "click": 14},
}

# Segment-average-health-score -> prediction modifier (TDD §14.3, step 2)
HEALTH_SCORE_PREDICTION_MODIFIERS: tuple[tuple[float, float], ...] = (
    (80, 1.10),
    (60, 1.00),
    (40, 0.90),
    (0, 0.75),
)

PREDICTION_CAPS: dict[str, float] = {
    "delivery": 99,
    "open": 95,
    "click": 50,
}

# ---------------------------------------------------------------------------
# Campaign lifecycle
# ---------------------------------------------------------------------------

# Per recommended resolution: top-level campaign status drops the unused
# 'sent' value from the PRD/TDD CHECK constraint - 'sending' already covers
# the in-flight state, and only communication_logs need a per-recipient
# 'sent' status (set by campaign_service right after dispatch, before any
# delivery callback arrives).
CAMPAIGN_STATUSES: tuple[str, ...] = ("draft", "sending", "completed", "failed")

COMMUNICATION_STATUSES: tuple[str, ...] = (
    "pending",
    "sent",
    "delivered",
    "failed",
    "opened",
    "read",
    "clicked",
)

# Forward-only lifecycle ordering for communication_logs (TDD §17)
COMMUNICATION_STATUS_ORDER: tuple[str, ...] = (
    "pending",
    "sent",
    "delivered",
    "opened",
    "read",
    "clicked",
)

# ---------------------------------------------------------------------------
# Customers / churn
# ---------------------------------------------------------------------------

CHURN_RISK_LEVELS: tuple[str, ...] = ("low", "medium", "high")

CUSTOMER_SORT_FIELDS: tuple[str, ...] = (
    "name",
    "email",
    "city",
    "total_spend",
    "order_count",
    "last_order_date",
    "health_score",
    "created_at",
)

# ---------------------------------------------------------------------------
# Customer health score (TDD §12) & churn detection (TDD §13)
# ---------------------------------------------------------------------------

# Relative weights of the four health-score factors (must sum to 1.0)
HEALTH_SCORE_WEIGHTS: dict[str, float] = {
    "recency": 0.30,
    "frequency": 0.25,
    "monetary": 0.25,
    "engagement": 0.20,
}

# Recency factor: (days_since_last_order -> score), piecewise-linear (TDD §12.2)
RECENCY_SCORE_BREAKPOINTS: tuple[tuple[float, float], ...] = (
    (0, 100),
    (30, 70),
    (60, 40),
    (90, 20),
    (120, 0),
)

# Frequency factor: (order_count -> score), piecewise-linear (TDD §12.2).
# The (0, 0) anchor is not in the TDD table but is a reasonable extrapolation
# below the documented "1 order = 20" breakpoint.
FREQUENCY_SCORE_BREAKPOINTS: tuple[tuple[float, float], ...] = (
    (0, 0),
    (1, 20),
    (3, 50),
    (5, 70),
    (8, 100),
)

# Monetary factor: (percentile rank threshold -> score), highest match wins (TDD §12.2)
MONETARY_PERCENTILE_TIERS: tuple[tuple[float, float], ...] = (
    (90, 100),
    (75, 80),
    (50, 60),
    (25, 30),
    (0, 10),
)

# Engagement factor: best communication_log status across the customer's most
# recent campaigns (TDD §12.2)
ENGAGEMENT_LOOKBACK_LIMIT = 3
ENGAGEMENT_NEVER_RECEIVED_SCORE: float = 50.0
ENGAGEMENT_STATUS_SCORES: dict[str, float] = {
    "clicked": 100,
    "read": 80,
    "opened": 60,
    "delivered": 30,
    "sent": 30,
    "pending": 30,
    "failed": 10,
}

# Churn decision thresholds (TDD §13.3)
CHURN_HEALTH_SCORE_LOW_RISK_MIN = 70
CHURN_HEALTH_SCORE_HIGH_RISK_MAX = 40
CHURN_RECENCY_LOW_RISK_MAX_DAYS = 30
CHURN_RECENCY_HIGH_RISK_MIN_DAYS = 90

# ---------------------------------------------------------------------------
# Segmentation rule engine (TDD §7.3)
# ---------------------------------------------------------------------------

SEGMENT_LOGIC: tuple[str, ...] = ("AND", "OR")

OPERATORS: tuple[str, ...] = (
    "eq",
    "neq",
    "gt",
    "gte",
    "lt",
    "lte",
    "contains",
    "within_days",
    "not_within_days",
)

_NUMERIC_OPERATORS: tuple[str, ...] = ("eq", "neq", "gt", "gte", "lt", "lte")
_DATE_OPERATORS: tuple[str, ...] = (*_NUMERIC_OPERATORS, "within_days", "not_within_days")
_STRING_EQ_OPERATORS: tuple[str, ...] = ("eq", "neq")
_STRING_CONTAINS_OPERATORS: tuple[str, ...] = ("contains",)

# Maps each allowed segment field to the operators valid for it.
SEGMENT_FIELDS: dict[str, tuple[str, ...]] = {
    "name": _STRING_CONTAINS_OPERATORS,
    "email": _STRING_CONTAINS_OPERATORS,
    "city": _STRING_EQ_OPERATORS,
    "total_spend": _NUMERIC_OPERATORS,
    "order_count": _NUMERIC_OPERATORS,
    "last_order_date": _DATE_OPERATORS,
    "avg_order_value": _NUMERIC_OPERATORS,
    "health_score": _NUMERIC_OPERATORS,
    "churn_risk": _STRING_EQ_OPERATORS,
    "created_at": _DATE_OPERATORS,
}
