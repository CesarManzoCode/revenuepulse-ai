from __future__ import annotations

from collections.abc import Callable

from app.domain.repositories import UnitOfWork
from app.infrastructure.analytics.service import PandasAnalyticsEngine
from app.use_cases.dto import LifecycleMetrics, OverviewMetrics, RevenueAttributionRecord


class AnalyticsService:
    """Reads repository data and delegates analytics calculations to pandas."""

    def __init__(self, *, uow_factory: Callable[[], UnitOfWork], analytics_engine: PandasAnalyticsEngine):
        self.uow_factory = uow_factory
        self.analytics_engine = analytics_engine

    def get_overview(self) -> OverviewMetrics:
        with self.uow_factory() as uow:
            leads = uow.leads.list(limit=2000)
            interactions = uow.interactions.list_all(limit=5000)
            sales = uow.sales.list(limit=2000)
            automation_events = uow.automation_events.list(limit=2000)
        return self.analytics_engine.build_overview(
            leads=leads,
            interactions=interactions,
            sales=sales,
            automation_events=automation_events,
        )

    def get_revenue_attribution(self) -> list[RevenueAttributionRecord]:
        with self.uow_factory() as uow:
            leads = uow.leads.list(limit=2000)
            sales = uow.sales.list(limit=2000)
            campaigns = uow.campaigns.list(limit=300)
        return self.analytics_engine.build_revenue_attribution(leads=leads, sales=sales, campaigns=campaigns)

    def get_lifecycle_metrics(self) -> LifecycleMetrics:
        with self.uow_factory() as uow:
            leads = uow.leads.list(limit=2000)
            interactions = uow.interactions.list_all(limit=5000)
            sales = uow.sales.list(limit=2000)
        return self.analytics_engine.build_lifecycle_metrics(leads=leads, interactions=interactions, sales=sales)
