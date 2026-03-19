from __future__ import annotations

from app.core.dependencies import (
    build_analytics_service,
    build_automation_service,
    build_campaign_service,
    build_lead_service,
    get_csv_importer,
)
from app.infrastructure.integrations.csv_importer import CSVLeadImporter
from app.use_cases.analytics_use_cases import AnalyticsService
from app.use_cases.automation_use_cases import AutomationService
from app.use_cases.campaign_use_cases import CampaignService
from app.use_cases.lead_use_cases import LeadService


def get_lead_service() -> LeadService:
    return build_lead_service()


def get_campaign_service() -> CampaignService:
    return build_campaign_service()


def get_analytics_service() -> AnalyticsService:
    return build_analytics_service()


def get_automation_service() -> AutomationService:
    return build_automation_service()


def get_csv_import_service() -> CSVLeadImporter:
    return get_csv_importer()
