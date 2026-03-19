from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4

from app.domain.enums import (
    AutomationAction,
    AutomationEventStatus,
    AutomationEventType,
    CampaignChannel,
    CampaignStatus,
    InteractionChannel,
    InteractionDirection,
    InteractionType,
    LeadSource,
    LeadStatus,
)


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


@dataclass(slots=True)
class Lead:
    id: UUID = field(default_factory=uuid4)
    full_name: str = ""
    company_name: str | None = None
    email: str | None = None
    phone: str | None = None
    source: LeadSource = LeadSource.WEBSITE_FORM
    status: LeadStatus = LeadStatus.NEW
    campaign_id: UUID | None = None
    score: int = 0
    score_reasoning: dict[str, Any] = field(default_factory=dict)
    behavior_summary: dict[str, Any] = field(default_factory=dict)
    recommended_next_step: str | None = None
    expected_value: float = 0.0
    owner: str | None = None
    tags: list[str] = field(default_factory=list)
    notes: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=utcnow)
    updated_at: datetime = field(default_factory=utcnow)
    last_contacted_at: datetime | None = None
    last_interaction_at: datetime | None = None


@dataclass(slots=True)
class Interaction:
    id: UUID = field(default_factory=uuid4)
    lead_id: UUID = field(default_factory=uuid4)
    channel: InteractionChannel = InteractionChannel.SYSTEM
    direction: InteractionDirection = InteractionDirection.INTERNAL
    kind: InteractionType = InteractionType.NOTE
    subject: str | None = None
    content: str = ""
    sentiment: float = 0.0
    occurred_at: datetime = field(default_factory=utcnow)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class Sale:
    id: UUID = field(default_factory=uuid4)
    lead_id: UUID = field(default_factory=uuid4)
    campaign_id: UUID | None = None
    amount: float = 0.0
    currency: str = "USD"
    stage: str = "won"
    closed_at: datetime = field(default_factory=utcnow)
    metadata: dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=utcnow)


@dataclass(slots=True)
class Campaign:
    id: UUID = field(default_factory=uuid4)
    name: str = ""
    slug: str = ""
    channel: CampaignChannel = CampaignChannel.EMAIL
    status: CampaignStatus = CampaignStatus.DRAFT
    budget: float = 0.0
    goals: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)
    started_at: datetime = field(default_factory=utcnow)
    ended_at: datetime | None = None
    created_at: datetime = field(default_factory=utcnow)
    updated_at: datetime = field(default_factory=utcnow)


@dataclass(slots=True)
class AutomationEvent:
    id: UUID = field(default_factory=uuid4)
    lead_id: UUID | None = None
    event_type: AutomationEventType = AutomationEventType.EVENT_LOGGED
    rule_name: str = ""
    action: AutomationAction = AutomationAction.LOG_EVENT
    status: AutomationEventStatus = AutomationEventStatus.PENDING
    description: str = ""
    payload: dict[str, Any] = field(default_factory=dict)
    requires_human_review: bool = False
    created_at: datetime = field(default_factory=utcnow)
    executed_at: datetime | None = None


@dataclass(slots=True)
class LeadScoreBreakdown:
    score: int
    components: dict[str, float]
    reasons: list[str]
    next_best_actions: list[str]


@dataclass(slots=True)
class BehaviorInsights:
    dominant_channel: str
    engagement_velocity: float
    buying_signals: list[str]
    risk_signals: list[str]
    days_since_last_touch: int
    likelihood_to_convert: float
    urgency: float


@dataclass(slots=True)
class MessageRecommendation:
    channel: str
    subject: str
    body: str
    rationale: str
    confidence: float


@dataclass(slots=True)
class AutomationInstruction:
    rule_name: str
    action: AutomationAction
    description: str
    payload: dict[str, Any]
    requires_human_review: bool = False
