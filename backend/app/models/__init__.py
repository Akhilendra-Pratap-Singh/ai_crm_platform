"""SQLAlchemy ORM models. Imported here so Alembic's autogenerate can
discover all tables via Base.metadata."""

from app.models.base import Base, BaseModel
from app.models.campaign import Campaign
from app.models.communication_log import CommunicationLog
from app.models.customer import Customer
from app.models.order import Order
from app.models.segment import Segment

__all__ = [
    "Base",
    "BaseModel",
    "Campaign",
    "CommunicationLog",
    "Customer",
    "Order",
    "Segment",
]
