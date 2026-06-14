from app.repositories.base import BaseRepository
from app.repositories.campaign_repository import CampaignRepository
from app.repositories.communication_log_repository import CommunicationLogRepository
from app.repositories.customer_repository import CustomerRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.segment_repository import SegmentRepository

__all__ = [
    "BaseRepository",
    "CampaignRepository",
    "CommunicationLogRepository",
    "CustomerRepository",
    "OrderRepository",
    "SegmentRepository",
]
