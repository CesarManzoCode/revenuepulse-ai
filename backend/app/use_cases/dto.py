from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from uuid import UUID

from app.domain.entities import Interaction, Lead
from app.domain.enums import CampaignChannel, CampaignStatus, InteractionChannel, InteractionDirection, InteractionType, LeadSource


@dataclass(slots=True)
class CreateLeadCommand:
    full_name: str
    company_name: str | None = None
    email: str | None = None
    phone: str | None = None
    source: LeadSource = LeadSource.WEBSITE_FORM
    campaign_slug: str | None = None
    expected_value: float = 0.0
    owner: str | None = None
    tags: list[str] = field(default_factory=list)
    notes: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class AddInteractionCommand:
    lead_id: UUID
    channel: InteractionChannel
    direction: InteractionDirection
    kind: InteractionType
    content: str
    subject: str | None = None
    sentiment: float = 0.0
    occurred_at: datetime | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class CreateSaleCommand:
    lead_id: UUID
    amount: float
    currency: str = "USD"
    stage: str = "won"
    campaign_id: UUID | None = None
    closed_at: datetime | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class CreateCampaignCommand:
    name: str
    slug: str
    channel: CampaignChannel
    status: CampaignStatus = CampaignStatus.DRAFT
    budget: float = 0.0
    goals: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)
    started_at: datetime | None = None
    ended_at: datetime | None = None


@dataclass(slots=True)
class LeadProfile:
    lead: Lead
    interactions: list[Interaction]


@dataclass(slots=True)
class OverviewMetrics:
    total_leads: int
    hot_leads: int
    open_opportunities: int
    won_revenue: float
    average_score: float
    followups_overdue: int
    active_alerts: int
    stage_distribution: dict[str, int]
    channel_mix: dict[str, int]
    revenue_trend: dict[str, float]


@dataclass(slots=True)
class RevenueAttributionRecord:
    source: str
    campaign_name: str
    revenue: float
    deals: int
    average_deal_size: float
    revenue_share_pct: float


@dataclass(slots=True)
class LifecycleMetrics:
    average_hours_to_first_response: float
    average_days_to_win: float
    stale_active_leads: int
    conversion_rate_by_source: dict[str, float]
    lifecycle_stage_counts: dict[str, int]


@dataclass(slots=True)
class CampaignPerformanceRecord:
    campaign_id: UUID
    name: str
    channel: str
    status: str
    budget: float
    leads: int
    qualified_leads: int
    won_deals: int
    revenue: float
    pipeline_value: float
    conversion_rate: float
    roi_pct: float


@dataclass(slots=True)
class AutomationRunResult:
    triggered_events: int
    executed_messages: int
    created_alerts: int
    skipped_events: int
