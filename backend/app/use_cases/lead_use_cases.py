from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timezone
from uuid import UUID

from app.domain.entities import Interaction, Lead, Sale
from app.domain.enums import InteractionDirection, InteractionType, LeadSource, LeadStatus
from app.domain.exceptions import ConflictError, EntityNotFoundError, ValidationError
from app.domain.repositories import UnitOfWork
from app.domain.services import BehaviorAnalyzer, LeadScoringService, MessageRecommendationService
from app.use_cases.dto import AddInteractionCommand, CreateLeadCommand, CreateSaleCommand, LeadProfile


class LeadService:
    """Coordinates lead lifecycle operations and AI-enriched intelligence refresh."""

    def __init__(
        self,
        *,
        uow_factory: Callable[[], UnitOfWork],
        scoring_service: LeadScoringService,
        behavior_analyzer: BehaviorAnalyzer,
        recommendation_service: MessageRecommendationService,
    ):
        self.uow_factory = uow_factory
        self.scoring_service = scoring_service
        self.behavior_analyzer = behavior_analyzer
        self.recommendation_service = recommendation_service

    def list_leads(
        self,
        *,
        status: str | None = None,
        source: str | None = None,
        campaign_id: UUID | None = None,
        query: str | None = None,
    ) -> list[Lead]:
        with self.uow_factory() as uow:
            return uow.leads.list(status=status, source=source, campaign_id=campaign_id, query=query)

    def get_lead_profile(self, lead_id: UUID) -> LeadProfile:
        with self.uow_factory() as uow:
            lead = uow.leads.get(lead_id)
            if not lead:
                raise EntityNotFoundError(f"Lead {lead_id} was not found.")
            interactions = uow.interactions.list_for_lead(lead_id)
            return LeadProfile(lead=lead, interactions=interactions)

    def create_lead(self, command: CreateLeadCommand) -> Lead:
        if not command.email and not command.phone:
            raise ValidationError("At least one contact method (email or phone) is required.")
        with self.uow_factory() as uow:
            existing = uow.leads.get_by_contact(command.email, command.phone)
            if existing:
                raise ConflictError("Lead already exists for the provided email or phone.")

            campaign_id = None
            if command.campaign_slug:
                campaign = uow.campaigns.get_by_slug(command.campaign_slug)
                if not campaign:
                    raise EntityNotFoundError(f"Campaign slug '{command.campaign_slug}' was not found.")
                campaign_id = campaign.id

            lead = Lead(
                full_name=command.full_name,
                company_name=command.company_name,
                email=command.email,
                phone=command.phone,
                source=command.source,
                campaign_id=campaign_id,
                expected_value=command.expected_value,
                owner=command.owner,
                tags=command.tags,
                notes=command.notes,
                metadata=command.metadata,
            )
            lead = uow.leads.add(lead)
            self._refresh_intelligence(uow, lead.id)
            uow.commit()
            refreshed = uow.leads.get(lead.id)
            if not refreshed:
                raise EntityNotFoundError(f"Lead {lead.id} was not found after creation.")
            return refreshed

    def import_leads(self, commands: list[CreateLeadCommand]) -> list[Lead]:
        imported: list[Lead] = []
        with self.uow_factory() as uow:
            for command in commands:
                if not command.full_name:
                    continue
                existing = uow.leads.get_by_contact(command.email, command.phone)
                if existing:
                    continue
                campaign_id = None
                if command.campaign_slug:
                    campaign = uow.campaigns.get_by_slug(command.campaign_slug)
                    campaign_id = campaign.id if campaign else None
                lead = Lead(
                    full_name=command.full_name,
                    company_name=command.company_name,
                    email=command.email,
                    phone=command.phone,
                    source=command.source,
                    campaign_id=campaign_id,
                    expected_value=command.expected_value,
                    owner=command.owner,
                    tags=command.tags,
                    notes=command.notes,
                    metadata=command.metadata,
                )
                created = uow.leads.add(lead)
                self._refresh_intelligence(uow, created.id)
                imported.append(created)
            uow.commit()
            return imported

    def add_interaction(self, command: AddInteractionCommand) -> Interaction:
        with self.uow_factory() as uow:
            lead = uow.leads.get(command.lead_id)
            if not lead:
                raise EntityNotFoundError(f"Lead {command.lead_id} was not found.")

            interaction = Interaction(
                lead_id=command.lead_id,
                channel=command.channel,
                direction=command.direction,
                kind=command.kind,
                subject=command.subject,
                content=command.content,
                sentiment=command.sentiment,
                occurred_at=command.occurred_at or datetime.now(timezone.utc),
                metadata=command.metadata,
            )
            created = uow.interactions.add(interaction)

            lead.last_interaction_at = created.occurred_at
            if command.direction == InteractionDirection.OUTBOUND:
                lead.last_contacted_at = created.occurred_at
            lead.status = self._evolve_status(lead.status, command.kind)
            lead.updated_at = datetime.now(timezone.utc)
            uow.leads.update(lead)
            self._refresh_intelligence(uow, lead.id)
            uow.commit()
            return created

    def create_sale(self, command: CreateSaleCommand) -> Sale:
        with self.uow_factory() as uow:
            lead = uow.leads.get(command.lead_id)
            if not lead:
                raise EntityNotFoundError(f"Lead {command.lead_id} was not found.")
            sale = Sale(
                lead_id=command.lead_id,
                campaign_id=command.campaign_id or lead.campaign_id,
                amount=command.amount,
                currency=command.currency,
                stage=command.stage,
                closed_at=command.closed_at or datetime.now(timezone.utc),
                metadata=command.metadata,
            )
            created = uow.sales.add(sale)
            lead.status = LeadStatus.WON if command.stage == "won" else lead.status
            lead.expected_value = max(lead.expected_value, command.amount)
            lead.last_interaction_at = created.closed_at
            lead.updated_at = datetime.now(timezone.utc)
            uow.leads.update(lead)
            self._refresh_intelligence(uow, lead.id)
            uow.commit()
            return created

    def recalculate_score(self, lead_id: UUID) -> Lead:
        with self.uow_factory() as uow:
            lead = uow.leads.get(lead_id)
            if not lead:
                raise EntityNotFoundError(f"Lead {lead_id} was not found.")
            self._refresh_intelligence(uow, lead_id)
            uow.commit()
            refreshed = uow.leads.get(lead_id)
            if not refreshed:
                raise EntityNotFoundError(f"Lead {lead_id} disappeared during scoring.")
            return refreshed

    def recommend_message(self, lead_id: UUID, *, use_llm: bool = False):
        with self.uow_factory() as uow:
            lead = uow.leads.get(lead_id)
            if not lead:
                raise EntityNotFoundError(f"Lead {lead_id} was not found.")
            interactions = uow.interactions.list_for_lead(lead_id)
            behavior = self.behavior_analyzer.analyze(lead, interactions)
            return self.recommendation_service.recommend(lead, interactions, behavior, use_llm=use_llm)

    def get_pipeline(self) -> dict[str, list[Lead]]:
        pipeline: dict[str, list[Lead]] = {}
        with self.uow_factory() as uow:
            leads = uow.leads.list(limit=500)
            for lead in leads:
                pipeline.setdefault(lead.status.value, []).append(lead)
        return pipeline

    def ingest_whatsapp_webhook(
        self,
        *,
        sender_name: str,
        phone: str,
        message: str,
        company_name: str | None = None,
        campaign_slug: str | None = None,
        metadata: dict | None = None,
    ) -> Lead:
        return self._ingest_channel_message(
            source=LeadSource.WHATSAPP,
            full_name=sender_name,
            email=None,
            phone=phone,
            company_name=company_name,
            content=message,
            campaign_slug=campaign_slug,
            metadata=metadata or {},
        )

    def ingest_email_webhook(
        self,
        *,
        full_name: str,
        email: str,
        body: str,
        subject: str | None = None,
        company_name: str | None = None,
        phone: str | None = None,
        campaign_slug: str | None = None,
        metadata: dict | None = None,
    ) -> Lead:
        return self._ingest_channel_message(
            source=LeadSource.EMAIL,
            full_name=full_name,
            email=email,
            phone=phone,
            company_name=company_name,
            content=body,
            subject=subject,
            campaign_slug=campaign_slug,
            metadata=metadata or {},
        )

    def _ingest_channel_message(
        self,
        *,
        source: LeadSource,
        full_name: str,
        email: str | None,
        phone: str | None,
        company_name: str | None,
        content: str,
        subject: str | None = None,
        campaign_slug: str | None = None,
        metadata: dict | None = None,
    ) -> Lead:
        with self.uow_factory() as uow:
            lead = uow.leads.get_by_contact(email, phone)
            if not lead:
                campaign_id = None
                if campaign_slug:
                    campaign = uow.campaigns.get_by_slug(campaign_slug)
                    campaign_id = campaign.id if campaign else None
                lead = uow.leads.add(
                    Lead(
                        full_name=full_name,
                        company_name=company_name,
                        email=email,
                        phone=phone,
                        source=source,
                        campaign_id=campaign_id,
                        metadata=metadata or {},
                    )
                )

            interaction = Interaction(
                lead_id=lead.id,
                channel=self._source_to_channel(source),
                direction=InteractionDirection.INBOUND,
                kind=InteractionType.INBOUND_MESSAGE,
                subject=subject,
                content=content,
                sentiment=self._estimate_sentiment(content),
                metadata=metadata or {},
            )
            uow.interactions.add(interaction)

            lead.last_interaction_at = interaction.occurred_at
            lead.status = LeadStatus.ENGAGED if lead.status == LeadStatus.NEW else lead.status
            lead.updated_at = datetime.now(timezone.utc)
            uow.leads.update(lead)
            self._refresh_intelligence(uow, lead.id)
            uow.commit()
            refreshed = uow.leads.get(lead.id)
            if not refreshed:
                raise EntityNotFoundError(f"Lead {lead.id} was not found after webhook ingestion.")
            return refreshed

    def _refresh_intelligence(self, uow: UnitOfWork, lead_id: UUID) -> None:
        lead = uow.leads.get(lead_id)
        if not lead:
            raise EntityNotFoundError(f"Lead {lead_id} was not found.")

        interactions = list(reversed(uow.interactions.list_for_lead(lead_id, limit=300)))
        all_leads = uow.leads.list(limit=2000)
        all_sales = uow.sales.list(limit=2000)

        source_total = len([item for item in all_leads if item.source == lead.source]) or 1
        source_won = len([item for item in all_leads if item.source == lead.source and item.status == LeadStatus.WON])
        historical_conversion_rate = source_won / source_total

        campaign_sales_total = sum(
            sale.amount for sale in all_sales if lead.campaign_id and sale.campaign_id == lead.campaign_id
        )
        campaign_revenue_factor = min(campaign_sales_total / 100000, 1.0) if campaign_sales_total else 0.0

        score = self.scoring_service.evaluate(
            lead,
            interactions,
            historical_conversion_rate=historical_conversion_rate,
            campaign_revenue_factor=campaign_revenue_factor,
        )
        lead.score = score.score
        lead.score_reasoning = {
            "components": score.components,
            "reasons": score.reasons,
            "next_best_actions": score.next_best_actions,
        }
        lead.recommended_next_step = score.next_best_actions[0] if score.next_best_actions else None

        behavior = self.behavior_analyzer.analyze(lead, interactions)
        lead.behavior_summary = {
            "dominant_channel": behavior.dominant_channel,
            "engagement_velocity": behavior.engagement_velocity,
            "buying_signals": behavior.buying_signals,
            "risk_signals": behavior.risk_signals,
            "days_since_last_touch": behavior.days_since_last_touch,
            "likelihood_to_convert": behavior.likelihood_to_convert,
            "urgency": behavior.urgency,
        }

        lead.status = self._evolve_status_from_intelligence(lead.status, lead.score, behavior)
        lead.updated_at = datetime.now(timezone.utc)
        uow.leads.update(lead)

    def _evolve_status(self, current: LeadStatus, kind: InteractionType) -> LeadStatus:
        if kind == InteractionType.DEMO_REQUESTED:
            return LeadStatus.QUALIFIED
        if kind == InteractionType.PRICING_DISCUSSION:
            return LeadStatus.OPPORTUNITY
        if kind == InteractionType.MEETING_SCHEDULED:
            return LeadStatus.PROPOSAL if current == LeadStatus.OPPORTUNITY else LeadStatus.QUALIFIED
        if kind == InteractionType.UNSUBSCRIBE:
            return LeadStatus.DORMANT
        if current == LeadStatus.NEW and kind == InteractionType.INBOUND_MESSAGE:
            return LeadStatus.ENGAGED
        return current

    def _evolve_status_from_intelligence(self, current: LeadStatus, score: int, behavior) -> LeadStatus:
        if current in {LeadStatus.WON, LeadStatus.LOST}:
            return current
        if behavior.risk_signals and current == LeadStatus.NEW:
            return LeadStatus.DORMANT
        if score >= 85:
            return LeadStatus.OPPORTUNITY if current not in {LeadStatus.PROPOSAL, LeadStatus.WON} else current
        if score >= 70 and current in {LeadStatus.NEW, LeadStatus.ENGAGED}:
            return LeadStatus.QUALIFIED
        if score < 35 and behavior.days_since_last_touch >= 10:
            return LeadStatus.DORMANT
        return current

    def _estimate_sentiment(self, content: str) -> float:
        normalized = content.lower()
        positive_hits = sum(term in normalized for term in ["demo", "pricing", "interested", "rollout", "budget"])
        negative_hits = sum(term in normalized for term in ["later", "not interested", "unsubscribe", "concern"])
        score = (positive_hits - negative_hits) / 4
        return max(min(score, 1.0), -1.0)

    def _source_to_channel(self, source: LeadSource):
        from app.domain.enums import InteractionChannel

        mapping = {
            LeadSource.WHATSAPP: InteractionChannel.WHATSAPP,
            LeadSource.EMAIL: InteractionChannel.EMAIL,
            LeadSource.CSV_IMPORT: InteractionChannel.CRM,
            LeadSource.CRM_SYNC: InteractionChannel.CRM,
            LeadSource.REFERRAL: InteractionChannel.PHONE,
            LeadSource.WEBSITE_FORM: InteractionChannel.WEB,
        }
        return mapping[source]
