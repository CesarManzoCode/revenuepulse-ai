from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timezone

from app.core.config import get_settings
from app.domain.entities import AutomationEvent
from app.domain.enums import (
    AutomationAction,
    AutomationEventStatus,
    AutomationEventType,
)
from app.domain.repositories import EmailGateway, UnitOfWork, WhatsAppGateway
from app.domain.services import AutomationRuleEngine, BehaviorAnalyzer, MessageRecommendationService
from app.use_cases.dto import AutomationRunResult


settings = get_settings()


class AutomationService:
    """Evaluates rules, executes actions, and persists automation events."""

    def __init__(
        self,
        *,
        uow_factory: Callable[[], UnitOfWork],
        behavior_analyzer: BehaviorAnalyzer,
        rule_engine: AutomationRuleEngine,
        recommendation_service: MessageRecommendationService,
        whatsapp_gateway: WhatsAppGateway,
        email_gateway: EmailGateway,
    ):
        self.uow_factory = uow_factory
        self.behavior_analyzer = behavior_analyzer
        self.rule_engine = rule_engine
        self.recommendation_service = recommendation_service
        self.whatsapp_gateway = whatsapp_gateway
        self.email_gateway = email_gateway

    def run_due_automations(self, *, use_llm: bool = False) -> AutomationRunResult:
        if not settings.automations_enabled:
            return AutomationRunResult(triggered_events=0, executed_messages=0, created_alerts=0, skipped_events=0)

        triggered_events = 0
        executed_messages = 0
        created_alerts = 0
        skipped_events = 0

        with self.uow_factory() as uow:
            leads = uow.leads.list(limit=500)
            for lead in leads:
                if lead.status.value in {"won", "lost"}:
                    continue

                interactions = list(reversed(uow.interactions.list_for_lead(lead.id, limit=300)))
                behavior = self.behavior_analyzer.analyze(lead, interactions)
                instructions = self.rule_engine.evaluate(
                    lead,
                    interactions,
                    behavior,
                    hot_lead_threshold=settings.hot_lead_threshold,
                    followup_hours=settings.followup_hours,
                )

                for instruction in instructions:
                    triggered_events += 1
                    if instruction.action == AutomationAction.SEND_MESSAGE:
                        recommendation = self.recommendation_service.recommend(
                            lead,
                            interactions,
                            behavior,
                            use_llm=use_llm,
                        )
                        provider_payload = self._send_message(lead, recommendation.subject, recommendation.body, recommendation.channel)
                        status = (
                            AutomationEventStatus.EXECUTED if provider_payload.get("status") in {"queued", "accepted"} else AutomationEventStatus.FAILED
                        )
                        event_type = AutomationEventType.MESSAGE_SENT
                        if status == AutomationEventStatus.EXECUTED:
                            executed_messages += 1
                            lead.last_contacted_at = datetime.now(timezone.utc)
                            lead.updated_at = datetime.now(timezone.utc)
                            uow.leads.update(lead)
                        else:
                            skipped_events += 1
                    elif instruction.action == AutomationAction.CREATE_ALERT:
                        provider_payload = {
                            **instruction.payload,
                            "lead_name": lead.full_name,
                            "contact": lead.email or lead.phone,
                            "score": lead.score,
                        }
                        status = AutomationEventStatus.PENDING
                        event_type = AutomationEventType.ALERT_CREATED
                        created_alerts += 1
                    else:
                        provider_payload = {
                            **instruction.payload,
                            "lead_name": lead.full_name,
                            "score": lead.score,
                        }
                        status = AutomationEventStatus.SKIPPED
                        event_type = AutomationEventType.EVENT_LOGGED
                        skipped_events += 1

                    event = AutomationEvent(
                        lead_id=lead.id,
                        event_type=event_type,
                        rule_name=instruction.rule_name,
                        action=instruction.action,
                        status=status,
                        description=instruction.description,
                        payload=provider_payload,
                        requires_human_review=instruction.requires_human_review,
                        executed_at=datetime.now(timezone.utc)
                        if status == AutomationEventStatus.EXECUTED
                        else None,
                    )
                    uow.automation_events.add(event)

            uow.commit()

        return AutomationRunResult(
            triggered_events=triggered_events,
            executed_messages=executed_messages,
            created_alerts=created_alerts,
            skipped_events=skipped_events,
        )

    def list_alerts(self):
        with self.uow_factory() as uow:
            return uow.automation_events.list(
                status=AutomationEventStatus.PENDING.value,
                requires_human_review=True,
                limit=200,
            )

    def list_events(self):
        with self.uow_factory() as uow:
            return uow.automation_events.list(limit=500)

    def _send_message(self, lead, subject: str, body: str, channel: str) -> dict:
        if channel == "whatsapp" and lead.phone:
            return self.whatsapp_gateway.send_message(
                phone=lead.phone,
                body=body,
                metadata={"lead_id": str(lead.id), "subject": subject},
            )
        if lead.email:
            return self.email_gateway.send_email(
                to_email=lead.email,
                subject=subject,
                body=body,
                metadata={"lead_id": str(lead.id), "channel": channel},
            )
        if lead.phone:
            return self.whatsapp_gateway.send_message(
                phone=lead.phone,
                body=body,
                metadata={"lead_id": str(lead.id), "subject": subject},
            )
        return {"status": "failed", "reason": "no_contact_method"}
