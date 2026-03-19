from __future__ import annotations

import uuid
from datetime import datetime, timezone
from enum import Enum

from sqlalchemy import JSON, DateTime, Enum as SAEnum, Float, ForeignKey, Integer, String, Text, Uuid
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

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


def enum_values(enum_cls: type[Enum]) -> list[str]:
    return [member.value for member in enum_cls]


class Base(DeclarativeBase):
    pass


class CampaignModel(Base):
    __tablename__ = "campaigns"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255))
    slug: Mapped[str] = mapped_column(String(120), unique=True)
    channel: Mapped[CampaignChannel] = mapped_column(
        SAEnum(CampaignChannel, name="campaign_channel", values_callable=enum_values)
    )
    status: Mapped[CampaignStatus] = mapped_column(
        SAEnum(CampaignStatus, name="campaign_status", values_callable=enum_values),
        default=CampaignStatus.DRAFT,
    )
    budget: Mapped[float] = mapped_column(Float, default=0.0)
    goals: Mapped[dict] = mapped_column(JSON, default=dict)
    metadata_payload: Mapped[dict] = mapped_column("metadata", JSON, default=dict)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    leads: Mapped[list["LeadModel"]] = relationship(back_populates="campaign")
    sales: Mapped[list["SaleModel"]] = relationship(back_populates="campaign")


class LeadModel(Base):
    __tablename__ = "leads"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    full_name: Mapped[str] = mapped_column(String(255))
    company_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    phone: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    source: Mapped[LeadSource] = mapped_column(
        SAEnum(LeadSource, name="lead_source", values_callable=enum_values),
        index=True,
    )
    status: Mapped[LeadStatus] = mapped_column(
        SAEnum(LeadStatus, name="lead_status", values_callable=enum_values),
        default=LeadStatus.NEW,
        index=True,
    )
    campaign_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("campaigns.id"), nullable=True, index=True)
    score: Mapped[int] = mapped_column(Integer, default=0)
    score_reasoning: Mapped[dict] = mapped_column(JSON, default=dict)
    behavior_summary: Mapped[dict] = mapped_column(JSON, default=dict)
    recommended_next_step: Mapped[str | None] = mapped_column(Text, nullable=True)
    expected_value: Mapped[float] = mapped_column(Float, default=0.0)
    owner: Mapped[str | None] = mapped_column(String(128), nullable=True)
    tags: Mapped[list] = mapped_column(JSON, default=list)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    metadata_payload: Mapped[dict] = mapped_column("metadata", JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)
    last_contacted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_interaction_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    campaign: Mapped[CampaignModel | None] = relationship(back_populates="leads")
    interactions: Mapped[list["InteractionModel"]] = relationship(
        back_populates="lead", cascade="all, delete-orphan"
    )
    sales: Mapped[list["SaleModel"]] = relationship(back_populates="lead", cascade="all, delete-orphan")
    automation_events: Mapped[list["AutomationEventModel"]] = relationship(back_populates="lead")


class InteractionModel(Base):
    __tablename__ = "interactions"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    lead_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("leads.id"), index=True)
    channel: Mapped[InteractionChannel] = mapped_column(
        SAEnum(InteractionChannel, name="interaction_channel", values_callable=enum_values),
        index=True,
    )
    direction: Mapped[InteractionDirection] = mapped_column(
        SAEnum(InteractionDirection, name="interaction_direction", values_callable=enum_values)
    )
    kind: Mapped[InteractionType] = mapped_column(
        SAEnum(InteractionType, name="interaction_type", values_callable=enum_values),
        index=True,
    )
    subject: Mapped[str | None] = mapped_column(String(255), nullable=True)
    content: Mapped[str] = mapped_column(Text)
    sentiment: Mapped[float] = mapped_column(Float, default=0.0)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    metadata_payload: Mapped[dict] = mapped_column("metadata", JSON, default=dict)

    lead: Mapped[LeadModel] = relationship(back_populates="interactions")


class SaleModel(Base):
    __tablename__ = "sales"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    lead_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("leads.id"), index=True)
    campaign_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("campaigns.id"), nullable=True, index=True)
    amount: Mapped[float] = mapped_column(Float)
    currency: Mapped[str] = mapped_column(String(8), default="USD")
    stage: Mapped[str] = mapped_column(String(64), default="won")
    closed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    metadata_payload: Mapped[dict] = mapped_column("metadata", JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    lead: Mapped[LeadModel] = relationship(back_populates="sales")
    campaign: Mapped[CampaignModel | None] = relationship(back_populates="sales")


class AutomationEventModel(Base):
    __tablename__ = "automation_events"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    lead_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("leads.id"), nullable=True, index=True)
    event_type: Mapped[AutomationEventType] = mapped_column(
        SAEnum(AutomationEventType, name="automation_event_type", values_callable=enum_values)
    )
    rule_name: Mapped[str] = mapped_column(String(120))
    action: Mapped[AutomationAction] = mapped_column(
        SAEnum(AutomationAction, name="automation_action", values_callable=enum_values)
    )
    status: Mapped[AutomationEventStatus] = mapped_column(
        SAEnum(AutomationEventStatus, name="automation_event_status", values_callable=enum_values),
        index=True,
    )
    description: Mapped[str] = mapped_column(Text)
    payload: Mapped[dict] = mapped_column(JSON, default=dict)
    requires_human_review: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    executed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    lead: Mapped[LeadModel | None] = relationship(back_populates="automation_events")
