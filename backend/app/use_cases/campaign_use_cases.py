from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timezone

from app.domain.entities import Campaign
from app.domain.exceptions import ConflictError
from app.domain.repositories import UnitOfWork
from app.infrastructure.analytics.service import PandasAnalyticsEngine
from app.use_cases.dto import CampaignPerformanceRecord, CreateCampaignCommand


class CampaignService:
    """Handles campaign management and performance queries."""

    def __init__(self, *, uow_factory: Callable[[], UnitOfWork], analytics_engine: PandasAnalyticsEngine):
        self.uow_factory = uow_factory
        self.analytics_engine = analytics_engine

    def list_campaigns(self, *, status: str | None = None) -> list[Campaign]:
        with self.uow_factory() as uow:
            return uow.campaigns.list(status=status)

    def create_campaign(self, command: CreateCampaignCommand) -> Campaign:
        with self.uow_factory() as uow:
            existing = uow.campaigns.get_by_slug(command.slug)
            if existing:
                raise ConflictError(f"Campaign slug '{command.slug}' already exists.")
            campaign = Campaign(
                name=command.name,
                slug=command.slug,
                channel=command.channel,
                status=command.status,
                budget=command.budget,
                goals=command.goals,
                metadata=command.metadata,
                started_at=command.started_at or datetime.now(timezone.utc),
                ended_at=command.ended_at,
            )
            created = uow.campaigns.add(campaign)
            uow.commit()
            return created

    def performance(self) -> list[CampaignPerformanceRecord]:
        with self.uow_factory() as uow:
            campaigns = uow.campaigns.list(limit=300)
            leads = uow.leads.list(limit=2000)
            sales = uow.sales.list(limit=2000)
        return self.analytics_engine.build_campaign_performance(campaigns=campaigns, leads=leads, sales=sales)
