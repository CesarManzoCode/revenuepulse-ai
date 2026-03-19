from __future__ import annotations

from collections.abc import Callable

from app.core.db import SessionLocal
from app.domain.repositories import EmailGateway, LLMProvider, UnitOfWork, WhatsAppGateway
from app.domain.services import (
    AutomationRuleEngine,
    BehaviorAnalyzer,
    LeadScoringService,
    MessageRecommendationService,
)
from app.infrastructure.analytics.service import PandasAnalyticsEngine
from app.infrastructure.db.repositories import SQLAlchemyUnitOfWork
from app.infrastructure.integrations.csv_importer import CSVLeadImporter
from app.infrastructure.integrations.email import SendGridLikeEmailGateway
from app.infrastructure.integrations.llm import OptionalLLMRecommendationProvider
from app.infrastructure.integrations.whatsapp import TwilioLikeWhatsAppGateway
from app.use_cases.analytics_use_cases import AnalyticsService
from app.use_cases.automation_use_cases import AutomationService
from app.use_cases.campaign_use_cases import CampaignService
from app.use_cases.lead_use_cases import LeadService


def get_uow_factory() -> Callable[[], UnitOfWork]:
    return lambda: SQLAlchemyUnitOfWork(SessionLocal)


def get_whatsapp_gateway() -> WhatsAppGateway:
    return TwilioLikeWhatsAppGateway()


def get_email_gateway() -> EmailGateway:
    return SendGridLikeEmailGateway()


def get_llm_provider() -> LLMProvider:
    return OptionalLLMRecommendationProvider()


def build_lead_service() -> LeadService:
    recommendation_service = MessageRecommendationService(get_llm_provider())
    return LeadService(
        uow_factory=get_uow_factory(),
        scoring_service=LeadScoringService(),
        behavior_analyzer=BehaviorAnalyzer(),
        recommendation_service=recommendation_service,
    )


def build_campaign_service() -> CampaignService:
    return CampaignService(
        uow_factory=get_uow_factory(),
        analytics_engine=PandasAnalyticsEngine(),
    )


def build_analytics_service() -> AnalyticsService:
    return AnalyticsService(
        uow_factory=get_uow_factory(),
        analytics_engine=PandasAnalyticsEngine(),
    )


def build_automation_service() -> AutomationService:
    recommendation_service = MessageRecommendationService(get_llm_provider())
    return AutomationService(
        uow_factory=get_uow_factory(),
        behavior_analyzer=BehaviorAnalyzer(),
        rule_engine=AutomationRuleEngine(),
        recommendation_service=recommendation_service,
        whatsapp_gateway=get_whatsapp_gateway(),
        email_gateway=get_email_gateway(),
    )


def get_csv_importer() -> CSVLeadImporter:
    return CSVLeadImporter()
