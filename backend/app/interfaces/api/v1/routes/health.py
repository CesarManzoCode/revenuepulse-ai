from __future__ import annotations

from fastapi import APIRouter

from app.core.config import get_settings


router = APIRouter(prefix="/health", tags=["Health"])
settings = get_settings()


@router.get("")
def healthcheck() -> dict:
    return {
        "status": "ok",
        "environment": settings.app_env,
        "automations_enabled": settings.automations_enabled,
    }
