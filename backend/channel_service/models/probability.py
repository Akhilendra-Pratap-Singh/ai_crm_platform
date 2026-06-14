"""Per-channel delivery cascade probabilities and failure reasons (TDD §8.4).

Kept self-contained (rather than imported from the CRM's `app.utils.constants`)
so the Channel Service remains an independently deployable application.
"""

CHANNELS: tuple[str, ...] = ("whatsapp", "sms", "email", "rcs")

# Each value is the probability of reaching that stage, conditional on having
# reached the previous one (TDD §8.4): delivered (of sent), opened (of
# delivered), read (of opened), clicked (of read).
CHANNEL_PROBABILITY_PROFILES: dict[str, dict[str, float]] = {
    "whatsapp": {"delivered": 0.92, "opened": 0.72, "read": 0.80, "clicked": 0.35},
    "sms": {"delivered": 0.88, "opened": 0.55, "read": 0.65, "clicked": 0.20},
    "email": {"delivered": 0.85, "opened": 0.35, "read": 0.50, "clicked": 0.25},
    "rcs": {"delivered": 0.80, "opened": 0.60, "read": 0.70, "clicked": 0.30},
}

FAILURE_REASONS: dict[str, tuple[str, ...]] = {
    "whatsapp": ("phone_not_registered", "rate_limited", "template_rejected"),
    "sms": ("invalid_number", "carrier_blocked", "rate_limited"),
    "email": ("bounced", "spam_filtered", "invalid_address"),
    "rcs": ("device_not_supported", "carrier_not_supported", "timeout"),
}

# Seconds-range to sleep before rolling each stage (TDD §8.3).
DELAY_RANGES: dict[str, tuple[float, float]] = {
    "delivered": (1.0, 5.0),
    "opened": (2.0, 10.0),
    "read": (1.0, 5.0),
    "clicked": (3.0, 15.0),
}
