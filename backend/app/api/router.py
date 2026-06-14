from fastapi import APIRouter

from app.api.routers import ai, analytics, campaigns, copilot, customers, health, orders, receipts, segments

api_router = APIRouter(prefix="/api")

api_router.include_router(health.router)
api_router.include_router(customers.router)
api_router.include_router(orders.router)
api_router.include_router(segments.router)
api_router.include_router(campaigns.router)
api_router.include_router(analytics.router)
api_router.include_router(receipts.router)
api_router.include_router(copilot.router)
api_router.include_router(ai.router)
