"""Dependency-injection providers wiring repositories and services into
FastAPI routes via `Depends`.

Each provider takes the request-scoped `AsyncSession` (from `get_db`) and
constructs the repository/service it needs. FastAPI caches dependency
results per request, so a given repository/service is built at most once
per request even when shared by multiple other dependencies.
"""

from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.campaign_agent import CampaignAgent
from app.ai.copilot_service import CopilotService
from app.ai.groq_client import GroqClient
from app.ai.recommendation_agent import RecommendationAgent
from app.database import get_db
from app.repositories.campaign_repository import CampaignRepository
from app.repositories.communication_log_repository import CommunicationLogRepository
from app.repositories.customer_repository import CustomerRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.segment_repository import SegmentRepository
from app.services.analytics_service import AnalyticsService
from app.services.campaign_service import CampaignService
from app.services.customer_service import CustomerService
from app.services.order_service import OrderService
from app.services.segment_service import SegmentService

DbSession = Annotated[AsyncSession, Depends(get_db)]


# ---------------------------------------------------------------------------
# Repositories
# ---------------------------------------------------------------------------


def get_customer_repository(db: DbSession) -> CustomerRepository:
    return CustomerRepository(db)


def get_order_repository(db: DbSession) -> OrderRepository:
    return OrderRepository(db)


def get_segment_repository(db: DbSession) -> SegmentRepository:
    return SegmentRepository(db)


def get_campaign_repository(db: DbSession) -> CampaignRepository:
    return CampaignRepository(db)


def get_communication_log_repository(db: DbSession) -> CommunicationLogRepository:
    return CommunicationLogRepository(db)


CustomerRepositoryDep = Annotated[CustomerRepository, Depends(get_customer_repository)]
OrderRepositoryDep = Annotated[OrderRepository, Depends(get_order_repository)]
SegmentRepositoryDep = Annotated[SegmentRepository, Depends(get_segment_repository)]
CampaignRepositoryDep = Annotated[CampaignRepository, Depends(get_campaign_repository)]
CommunicationLogRepositoryDep = Annotated[CommunicationLogRepository, Depends(get_communication_log_repository)]


# ---------------------------------------------------------------------------
# Services
# ---------------------------------------------------------------------------


def get_customer_service(
    db: DbSession,
    customer_repo: CustomerRepositoryDep,
    order_repo: OrderRepositoryDep,
    communication_log_repo: CommunicationLogRepositoryDep,
) -> CustomerService:
    return CustomerService(db, customer_repo, order_repo, communication_log_repo)


CustomerServiceDep = Annotated[CustomerService, Depends(get_customer_service)]


def get_order_service(
    db: DbSession,
    order_repo: OrderRepositoryDep,
    customer_service: CustomerServiceDep,
) -> OrderService:
    return OrderService(db, order_repo, customer_service)


OrderServiceDep = Annotated[OrderService, Depends(get_order_service)]


def get_segment_service(
    db: DbSession,
    segment_repo: SegmentRepositoryDep,
    customer_repo: CustomerRepositoryDep,
) -> SegmentService:
    return SegmentService(db, segment_repo, customer_repo)


SegmentServiceDep = Annotated[SegmentService, Depends(get_segment_service)]


def get_campaign_service(
    db: DbSession,
    campaign_repo: CampaignRepositoryDep,
    communication_log_repo: CommunicationLogRepositoryDep,
    segment_service: SegmentServiceDep,
    customer_service: CustomerServiceDep,
) -> CampaignService:
    return CampaignService(db, campaign_repo, communication_log_repo, segment_service, customer_service)


CampaignServiceDep = Annotated[CampaignService, Depends(get_campaign_service)]


def get_analytics_service(
    db: DbSession,
    customer_repo: CustomerRepositoryDep,
    order_repo: OrderRepositoryDep,
    campaign_repo: CampaignRepositoryDep,
) -> AnalyticsService:
    return AnalyticsService(db, customer_repo, order_repo, campaign_repo)


AnalyticsServiceDep = Annotated[AnalyticsService, Depends(get_analytics_service)]


# ---------------------------------------------------------------------------
# AI (Groq) - agents and copilot service
# ---------------------------------------------------------------------------


def get_groq_client() -> GroqClient:
    return GroqClient()


GroqClientDep = Annotated[GroqClient, Depends(get_groq_client)]


def get_campaign_agent(groq_client: GroqClientDep) -> CampaignAgent:
    return CampaignAgent(groq_client)


CampaignAgentDep = Annotated[CampaignAgent, Depends(get_campaign_agent)]


def get_recommendation_agent(groq_client: GroqClientDep, segment_service: SegmentServiceDep) -> RecommendationAgent:
    return RecommendationAgent(groq_client, segment_service)


RecommendationAgentDep = Annotated[RecommendationAgent, Depends(get_recommendation_agent)]


def get_copilot_service(
    groq_client: GroqClientDep,
    segment_service: SegmentServiceDep,
    campaign_service: CampaignServiceDep,
    analytics_service: AnalyticsServiceDep,
    customer_service: CustomerServiceDep,
) -> CopilotService:
    return CopilotService(groq_client, segment_service, campaign_service, analytics_service, customer_service)


CopilotServiceDep = Annotated[CopilotService, Depends(get_copilot_service)]
