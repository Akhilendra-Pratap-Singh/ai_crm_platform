class ServiceError(Exception):
    """Base class for errors raised by the service layer.

    Routers (Phase 3) are expected to catch these and translate them into
    HTTP responses (e.g. NotFoundError -> 404, ValidationError -> 400).
    """


class NotFoundError(ServiceError):
    """Raised when a referenced entity does not exist."""


class ValidationError(ServiceError):
    """Raised when input fails a business-rule check not covered by Pydantic."""


class ConflictError(ServiceError):
    """Raised when an operation conflicts with the current state of an entity."""
