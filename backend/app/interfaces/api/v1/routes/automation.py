from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from app.interfaces.api.deps import get_automation_service
from app.interfaces.api.v1.schemas import AutomationEventResponse, AutomationRunResponse
from app.use_cases.automation_use_cases import AutomationService


router = APIRouter(prefix="/automation", tags=["Automation"])


@router.post("/run", response_model=AutomationRunResponse)
def run_automations(
    use_llm: bool = Query(default=False),
    service: AutomationService = Depends(get_automation_service),
):
    return AutomationRunResponse.model_validate(service.run_due_automations(use_llm=use_llm))


@router.get("/alerts", response_model=list[AutomationEventResponse])
def alerts(service: AutomationService = Depends(get_automation_service)):
    items = service.list_alerts()
    return [
        AutomationEventResponse(
            id=item.id,
            lead_id=item.lead_id,
            event_type=item.event_type.value,
            rule_name=item.rule_name,
            action=item.action.value,
            status=item.status.value,
            description=item.description,
            payload=item.payload,
            requires_human_review=item.requires_human_review,
            created_at=item.created_at,
            executed_at=item.executed_at,
        )
        for item in items
    ]


@router.get("/events", response_model=list[AutomationEventResponse])
def events(service: AutomationService = Depends(get_automation_service)):
    items = service.list_events()
    return [
        AutomationEventResponse(
            id=item.id,
            lead_id=item.lead_id,
            event_type=item.event_type.value,
            rule_name=item.rule_name,
            action=item.action.value,
            status=item.status.value,
            description=item.description,
            payload=item.payload,
            requires_human_review=item.requires_human_review,
            created_at=item.created_at,
            executed_at=item.executed_at,
        )
        for item in items
    ]
