from __future__ import annotations

from collections.abc import Callable
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.domain.entities import AutomationEvent, Campaign, Interaction, Lead, Sale
from app.domain.enums import AutomationEventStatus, CampaignStatus, LeadSource, LeadStatus
from app.domain.repositories import (
    AutomationEventRepository,
    CampaignRepository,
    InteractionRepository,
    LeadRepository,
    SaleRepository,
    UnitOfWork,
)
from app.infrastructure.db.models import AutomationEventModel, CampaignModel, InteractionModel, LeadModel, SaleModel


def _lead_to_domain(model: LeadModel) -> Lead:
    return Lead(
        id=model.id,
        full_name=model.full_name,
        company_name=model.company_name,
        email=model.email,
        phone=model.phone,
        source=model.source,
        status=model.status,
        campaign_id=model.campaign_id,
        score=model.score,
        score_reasoning=model.score_reasoning or {},
        behavior_summary=model.behavior_summary or {},
        recommended_next_step=model.recommended_next_step,
        expected_value=model.expected_value,
        owner=model.owner,
        tags=model.tags or [],
        notes=model.notes,
        metadata=model.metadata_payload or {},
        created_at=model.created_at,
        updated_at=model.updated_at,
        last_contacted_at=model.last_contacted_at,
        last_interaction_at=model.last_interaction_at,
    )


def _interaction_to_domain(model: InteractionModel) -> Interaction:
    return Interaction(
        id=model.id,
        lead_id=model.lead_id,
        channel=model.channel,
        direction=model.direction,
        kind=model.kind,
        subject=model.subject,
        content=model.content,
        sentiment=model.sentiment,
        occurred_at=model.occurred_at,
        metadata=model.metadata_payload or {},
    )


def _sale_to_domain(model: SaleModel) -> Sale:
    return Sale(
        id=model.id,
        lead_id=model.lead_id,
        campaign_id=model.campaign_id,
        amount=model.amount,
        currency=model.currency,
        stage=model.stage,
        closed_at=model.closed_at,
        metadata=model.metadata_payload or {},
        created_at=model.created_at,
    )


def _campaign_to_domain(model: CampaignModel) -> Campaign:
    return Campaign(
        id=model.id,
        name=model.name,
        slug=model.slug,
        channel=model.channel,
        status=model.status,
        budget=model.budget,
        goals=model.goals or {},
        metadata=model.metadata_payload or {},
        started_at=model.started_at,
        ended_at=model.ended_at,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def _automation_to_domain(model: AutomationEventModel) -> AutomationEvent:
    return AutomationEvent(
        id=model.id,
        lead_id=model.lead_id,
        event_type=model.event_type,
        rule_name=model.rule_name,
        action=model.action,
        status=model.status,
        description=model.description,
        payload=model.payload or {},
        requires_human_review=model.requires_human_review,
        created_at=model.created_at,
        executed_at=model.executed_at,
    )


class SQLAlchemyLeadRepository(LeadRepository):
    def __init__(self, session: Session):
        self.session = session

    def add(self, lead: Lead) -> Lead:
        model = LeadModel(
            id=lead.id,
            full_name=lead.full_name,
            company_name=lead.company_name,
            email=lead.email,
            phone=lead.phone,
            source=lead.source,
            status=lead.status,
            campaign_id=lead.campaign_id,
            score=lead.score,
            score_reasoning=lead.score_reasoning,
            behavior_summary=lead.behavior_summary,
            recommended_next_step=lead.recommended_next_step,
            expected_value=lead.expected_value,
            owner=lead.owner,
            tags=lead.tags,
            notes=lead.notes,
            metadata_payload=lead.metadata,
            created_at=lead.created_at,
            updated_at=lead.updated_at,
            last_contacted_at=lead.last_contacted_at,
            last_interaction_at=lead.last_interaction_at,
        )
        self.session.add(model)
        self.session.flush()
        return _lead_to_domain(model)

    def get(self, lead_id: UUID) -> Lead | None:
        model = self.session.get(LeadModel, lead_id)
        return _lead_to_domain(model) if model else None

    def get_by_contact(self, email: str | None, phone: str | None) -> Lead | None:
        filters = []
        if email:
            filters.append(LeadModel.email == email)
        if phone:
            filters.append(LeadModel.phone == phone)
        if not filters:
            return None
        query = select(LeadModel).where(or_(*filters)).limit(1)
        model = self.session.execute(query).scalar_one_or_none()
        return _lead_to_domain(model) if model else None

    def list(
        self,
        *,
        status: str | None = None,
        source: str | None = None,
        campaign_id: UUID | None = None,
        query: str | None = None,
        limit: int = 200,
    ) -> list[Lead]:
        statement = select(LeadModel).order_by(LeadModel.created_at.desc()).limit(limit)
        if status:
            statement = statement.where(LeadModel.status == LeadStatus(status))
        if source:
            statement = statement.where(LeadModel.source == LeadSource(source))
        if campaign_id:
            statement = statement.where(LeadModel.campaign_id == campaign_id)
        if query:
            pattern = f"%{query.lower()}%"
            statement = statement.where(
                or_(
                    LeadModel.full_name.ilike(pattern),
                    LeadModel.company_name.ilike(pattern),
                    LeadModel.email.ilike(pattern),
                )
            )
        return [_lead_to_domain(item) for item in self.session.execute(statement).scalars().all()]

    def update(self, lead: Lead) -> Lead:
        model = self.session.get(LeadModel, lead.id)
        if not model:
            raise ValueError(f"Lead {lead.id} does not exist.")
        model.full_name = lead.full_name
        model.company_name = lead.company_name
        model.email = lead.email
        model.phone = lead.phone
        model.source = lead.source
        model.status = lead.status
        model.campaign_id = lead.campaign_id
        model.score = lead.score
        model.score_reasoning = lead.score_reasoning
        model.behavior_summary = lead.behavior_summary
        model.recommended_next_step = lead.recommended_next_step
        model.expected_value = lead.expected_value
        model.owner = lead.owner
        model.tags = lead.tags
        model.notes = lead.notes
        model.metadata_payload = lead.metadata
        model.updated_at = lead.updated_at
        model.last_contacted_at = lead.last_contacted_at
        model.last_interaction_at = lead.last_interaction_at
        self.session.flush()
        return _lead_to_domain(model)


class SQLAlchemyInteractionRepository(InteractionRepository):
    def __init__(self, session: Session):
        self.session = session

    def add(self, interaction: Interaction) -> Interaction:
        model = InteractionModel(
            id=interaction.id,
            lead_id=interaction.lead_id,
            channel=interaction.channel,
            direction=interaction.direction,
            kind=interaction.kind,
            subject=interaction.subject,
            content=interaction.content,
            sentiment=interaction.sentiment,
            occurred_at=interaction.occurred_at,
            metadata_payload=interaction.metadata,
        )
        self.session.add(model)
        self.session.flush()
        return _interaction_to_domain(model)

    def list_for_lead(self, lead_id: UUID, *, limit: int = 200) -> list[Interaction]:
        statement = (
            select(InteractionModel)
            .where(InteractionModel.lead_id == lead_id)
            .order_by(InteractionModel.occurred_at.desc())
            .limit(limit)
        )
        return [_interaction_to_domain(item) for item in self.session.execute(statement).scalars().all()]

    def list_all(self, *, limit: int = 2000) -> list[Interaction]:
        statement = select(InteractionModel).order_by(InteractionModel.occurred_at.desc()).limit(limit)
        return [_interaction_to_domain(item) for item in self.session.execute(statement).scalars().all()]


class SQLAlchemySaleRepository(SaleRepository):
    def __init__(self, session: Session):
        self.session = session

    def add(self, sale: Sale) -> Sale:
        model = SaleModel(
            id=sale.id,
            lead_id=sale.lead_id,
            campaign_id=sale.campaign_id,
            amount=sale.amount,
            currency=sale.currency,
            stage=sale.stage,
            closed_at=sale.closed_at,
            metadata_payload=sale.metadata,
            created_at=sale.created_at,
        )
        self.session.add(model)
        self.session.flush()
        return _sale_to_domain(model)

    def list(self, *, campaign_id: UUID | None = None, limit: int = 2000) -> list[Sale]:
        statement = select(SaleModel).order_by(SaleModel.closed_at.desc()).limit(limit)
        if campaign_id:
            statement = statement.where(SaleModel.campaign_id == campaign_id)
        return [_sale_to_domain(item) for item in self.session.execute(statement).scalars().all()]


class SQLAlchemyCampaignRepository(CampaignRepository):
    def __init__(self, session: Session):
        self.session = session

    def add(self, campaign: Campaign) -> Campaign:
        model = CampaignModel(
            id=campaign.id,
            name=campaign.name,
            slug=campaign.slug,
            channel=campaign.channel,
            status=campaign.status,
            budget=campaign.budget,
            goals=campaign.goals,
            metadata_payload=campaign.metadata,
            started_at=campaign.started_at,
            ended_at=campaign.ended_at,
            created_at=campaign.created_at,
            updated_at=campaign.updated_at,
        )
        self.session.add(model)
        self.session.flush()
        return _campaign_to_domain(model)

    def get(self, campaign_id: UUID) -> Campaign | None:
        model = self.session.get(CampaignModel, campaign_id)
        return _campaign_to_domain(model) if model else None

    def get_by_slug(self, slug: str) -> Campaign | None:
        statement = select(CampaignModel).where(CampaignModel.slug == slug).limit(1)
        model = self.session.execute(statement).scalar_one_or_none()
        return _campaign_to_domain(model) if model else None

    def list(self, *, status: str | None = None, limit: int = 200) -> list[Campaign]:
        statement = select(CampaignModel).order_by(CampaignModel.started_at.desc()).limit(limit)
        if status:
            statement = statement.where(CampaignModel.status == CampaignStatus(status))
        return [_campaign_to_domain(item) for item in self.session.execute(statement).scalars().all()]

    def update(self, campaign: Campaign) -> Campaign:
        model = self.session.get(CampaignModel, campaign.id)
        if not model:
            raise ValueError(f"Campaign {campaign.id} does not exist.")
        model.name = campaign.value
        model.slug = campaign.slug
        model.channel = campaign.channel
        model.status = campaign.status
        model.budget = campaign.budget
        model.goals = campaign.goals
        model.metadata_payload = campaign.metadata
        model.started_at = campaign.started_at
        model.ended_at = campaign.ended_at
        model.updated_at = campaign.updated_at
        self.session.flush()
        return _campaign_to_domain(model)


class SQLAlchemyAutomationEventRepository(AutomationEventRepository):
    def __init__(self, session: Session):
        self.session = session

    def add(self, event: AutomationEvent) -> AutomationEvent:
        model = AutomationEventModel(
            id=event.id,
            lead_id=event.lead_id,
            event_type=event.event_type,
            rule_name=event.rule_name,
            action=event.action,
            status=event.status,
            description=event.description,
            payload=event.payload,
            requires_human_review=event.requires_human_review,
            created_at=event.created_at,
            executed_at=event.executed_at,
        )
        self.session.add(model)
        self.session.flush()
        return _automation_to_domain(model)

    def list(
        self,
        *,
        status: str | None = None,
        requires_human_review: bool | None = None,
        limit: int = 500,
    ) -> list[AutomationEvent]:
        statement = select(AutomationEventModel).order_by(AutomationEventModel.created_at.desc()).limit(limit)
        if status:
            statement = statement.where(AutomationEventModel.status == AutomationEventStatus(status))
        if requires_human_review is not None:
            statement = statement.where(AutomationEventModel.requires_human_review == requires_human_review)
        return [_automation_to_domain(item) for item in self.session.execute(statement).scalars().all()]


class SQLAlchemyUnitOfWork(UnitOfWork):
    def __init__(self, session_factory: Callable[[], Session]):
        self._session_factory = session_factory
        self.session: Session | None = None
        self.leads: LeadRepository
        self.interactions: InteractionRepository
        self.sales: SaleRepository
        self.campaigns: CampaignRepository
        self.automation_events: AutomationEventRepository

    def __enter__(self) -> "SQLAlchemyUnitOfWork":
        self.session = self._session_factory()
        self.leads = SQLAlchemyLeadRepository(self.session)
        self.interactions = SQLAlchemyInteractionRepository(self.session)
        self.sales = SQLAlchemySaleRepository(self.session)
        self.campaigns = SQLAlchemyCampaignRepository(self.session)
        self.automation_events = SQLAlchemyAutomationEventRepository(self.session)
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        if not self.session:
            return
        if exc:
            self.session.rollback()
        self.session.close()

    def commit(self) -> None:
        if self.session:
            self.session.commit()

    def rollback(self) -> None:
        if self.session:
            self.session.rollback()
