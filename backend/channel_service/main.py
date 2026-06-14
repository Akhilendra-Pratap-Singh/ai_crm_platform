"""Channel Service - standalone FastAPI app (TDD §2.1, §8).

Simulates outbound message delivery across WhatsApp, SMS, Email, and RCS,
reporting delivery progress back to the CRM via `POST /api/receipts`.

Run with:
    uvicorn channel_service.main:app --host 0.0.0.0 --port 8001
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from channel_service.routers import health, send

app = FastAPI(title="Channel Service", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(send.router)
