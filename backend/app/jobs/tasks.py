from __future__ import annotations

import logging

from app.core.dependencies import build_analytics_service, build_automation_service
from app.jobs.celery_app import celery_app


logger = logging.getLogger("app.jobs")


@celery_app.task(name="app.jobs.tasks.run_automation_sweep")
def run_automation_sweep() -> dict:
    service = build_automation_service()
    result = service.run_due_automations(use_llm=False)
    payload = {
        "triggered_events": result.triggered_events,
        "executed_messages": result.executed_messages,
        "created_alerts": result.created_alerts,
        "skipped_events": result.skipped_events,
    }
    logger.info("automation_sweep_completed", extra=payload)
    return payload


@celery_app.task(name="app.jobs.tasks.generate_daily_analytics_snapshot")
def generate_daily_analytics_snapshot() -> dict:
    analytics = build_analytics_service()
    overview = analytics.get_overview()
    revenue = analytics.get_revenue_attribution()
    payload = {
        "overview": overview.__dict__,
        "top_revenue_sources": [item.__dict__ for item in revenue[:5]],
    }
    logger.info("daily_analytics_snapshot", extra=payload)
    return payload
