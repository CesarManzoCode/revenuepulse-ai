from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.domain.enums import (
    CampaignChannel,
    CampaignStatus,
    InteractionChannel,
    InteractionDirection,
    InteractionType,
    LeadSource,
    LeadStatus,
)


class LeadCreateRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=255)
    company_name: str | None = None
    email: str | None = None
    phone: str | None = None
    source: LeadSource = LeadSource.WEBSITE_FORM
    campaign_slug: str | None = None
    expected_value: float = 0.0
    owner: str | None = None
    tags: list[str] = Field(default_factory=list)
    notes: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class LeadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    full_name: str
    company_name: str | None
    email: str | None
    phone: str | None
    source: LeadSource
    status: LeadStatus
    campaign_id: UUID | None
    score: int
    score_reasoning: dict[str, Any]
    behavior_summary: dict[str, Any]
    recommended_next_step: str | None
    expected_value: float
    owner: str | None
    tags: list[str]
    notes: str | None
    metadata: dict[str, Any]
    created_at: datetime
    updated_at: datetime
    last_contacted_at: datetime | None
    last_interaction_at: datetime | None


class InteractionCreateRequest(BaseModel):
    channel: InteractionChannel
    direction: InteractionDirection
    kind: InteractionType
    content: str = Field(min_length=1)
    subject: str | None = None
    sentiment: float = Field(default=0.0, ge=-1.0, le=1.0)
    occurred_at: datetime | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class InteractionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    lead_id: UUID
    channel: InteractionChannel
    direction: InteractionDirection
    kind: InteractionType
    subject: str | None
    content: str
    sentiment: float
    occurred_at: datetime
    metadata: dict[str, Any]


class LeadDetailResponse(BaseModel):
    lead: LeadResponse
    interactions: list[InteractionResponse]


class LeadScoreResponse(BaseModel):
    lead: LeadResponse
    score: int
    score_reasoning: dict[str, Any]
    recommended_next_step: str | None


class MessageRecommendationResponse(BaseModel):
    channel: str
    subject: str
    body: str
    rationale: str
    confidence: float


class SaleCreateRequest(BaseModel):
    lead_id: UUID
    amount: float = Field(gt=0)
    currency: str = "USD"
    stage: str = "won"
    campaign_id: UUID | None = None
    closed_at: datetime | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class SaleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    lead_id: UUID
    campaign_id: UUID | None
    amount: float
    currency: str
    stage: str
    closed_at: datetime
    metadata: dict[str, Any]
    created_at: datetime


class CampaignCreateRequest(BaseModel):
    name: str = Field(min_length=3, max_length=255)
    slug: str = Field(min_length=3, max_length=120)
    channel: CampaignChannel
    status: CampaignStatus = CampaignStatus.DRAFT
    budget: float = Field(ge=0)
    goals: dict[str, Any] = Field(default_factory=dict)
    metadata: dict[str, Any] = Field(default_factory=dict)
    started_at: datetime | None = None
    ended_at: datetime | None = None


class CampaignResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    slug: str
    channel: CampaignChannel
    status: CampaignStatus
    budget: float
    goals: dict[str, Any]
    metadata: dict[str, Any]
    started_at: datetime
    ended_at: datetime | None
    created_at: datetime
    updated_at: datetime


class CampaignPerformanceResponse(BaseModel):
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


class OverviewResponse(BaseModel):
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


class RevenueAttributionResponse(BaseModel):
    source: str
    campaign_name: str
    revenue: float
    deals: int
    average_deal_size: float
    revenue_share_pct: float


class LifecycleMetricsResponse(BaseModel):
    average_hours_to_first_response: float
    average_days_to_win: float
    stale_active_leads: int
    conversion_rate_by_source: dict[str, float]
    lifecycle_stage_counts: dict[str, int]


class WhatsAppWebhookRequest(BaseModel):
    sender_name: str
    phone: str
    company_name: str | None = None
    message: str
    campaign_slug: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class EmailWebhookRequest(BaseModel):
    full_name: str
    email: str
    company_name: str | None = None
    phone: str | None = None
    subject: str | None = None
    body: str
    campaign_slug: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class AutomationEventResponse(BaseModel):
    id: UUID
    lead_id: UUID | None
    event_type: str
    rule_name: str
    action: str
    status: str
    description: str
    payload: dict[str, Any]
    requires_human_review: bool
    created_at: datetime
    executed_at: datetime | None


class AutomationRunResponse(BaseModel):
    triggered_events: int
    executed_messages: int
    created_alerts: int
    skipped_events: int


class PipelineLeadCard(BaseModel):
    id: UUID
    full_name: str
    company_name: str | None
    score: int
    expected_value: float
    recommended_next_step: str | None
    owner: str | None
    source: LeadSource


class PipelineResponse(BaseModel):
    stages: dict[str, list[PipelineLeadCard]]


class ImportLeadsResponse(BaseModel):
    imported_count: int
    leads: list[LeadResponse]
