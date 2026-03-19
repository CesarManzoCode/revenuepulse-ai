from __future__ import annotations

from celery import Celery
from celery.schedules import crontab

from app.core.config import get_settings


settings = get_settings()

celery_app = Celery(
    "revenuepulse_ai",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.jobs.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    beat_schedule={
        "automation-sweep-every-10-minutes": {
            "task": "app.jobs.tasks.run_automation_sweep",
            "schedule": 600.0,
        },
        "daily-analytics-snapshot": {
            "task": "app.jobs.tasks.generate_daily_analytics_snapshot",
            "schedule": crontab(hour=0, minute=15),
        },
    },
)
