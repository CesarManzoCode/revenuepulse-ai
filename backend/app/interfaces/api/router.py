from __future__ import annotations

from fastapi import APIRouter

from app.interfaces.api.v1.routes import analytics, automation, campaigns, health, leads, sales, webhooks


api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(leads.router)
api_router.include_router(campaigns.router)
api_router.include_router(sales.router)
api_router.include_router(analytics.router)
api_router.include_router(webhooks.router)
api_router.include_router(automation.router)
