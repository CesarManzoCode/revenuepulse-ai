from __future__ import annotations

from datetime import datetime, timedelta, timezone

from app.domain.entities import AutomationEvent, Sale
from app.domain.enums import (
    AutomationAction,
    AutomationEventStatus,
    AutomationEventType,
    LeadStatus,
)
from app.infrastructure.analytics.service import PandasAnalyticsEngine


def test_overview_aggregates_key_metrics(build_lead):
    now = datetime.now(timezone.utc)
    lead_one = build_lead(score=88, status=LeadStatus.OPPORTUNITY)
    lead_two = build_lead(email="second@example.com", score=55, status=LeadStatus.QUALIFIED)
    sale = Sale(lead_id=lead_one.id, amount=20000, closed_at=now - timedelta(days=1))
    event = AutomationEvent(
        lead_id=lead_two.id,
        event_type=AutomationEventType.ALERT_CREATED,
        rule_name="risk",
        action=AutomationAction.CREATE_ALERT,
        status=AutomationEventStatus.PENDING,
        description="Need review",
        requires_human_review=True,
    )

    overview = PandasAnalyticsEngine().build_overview(
        leads=[lead_one, lead_two],
        interactions=[],
        sales=[sale],
        automation_events=[event],
    )

    assert overview.total_leads == 2
    assert overview.hot_leads == 1
    assert overview.won_revenue == 20000
    assert overview.active_alerts == 1
