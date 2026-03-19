"""Initial RevenuePulse AI schema."""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql


revision = "20260319_0001"
down_revision = None
branch_labels = None
depends_on = None


lead_source = postgresql.ENUM(
    "whatsapp",
    "email",
    "csv_import",
    "crm_sync",
    "referral",
    "website_form",
    name="lead_source",
    create_type=False,
)
lead_status = postgresql.ENUM(
    "new",
    "engaged",
    "qualified",
    "opportunity",
    "proposal",
    "won",
    "lost",
    "dormant",
    name="lead_status",
    create_type=False,
)
campaign_channel = postgresql.ENUM(
    "email",
    "whatsapp",
    "crm",
    "paid_ads",
    "partner",
    "outbound_sales",
    name="campaign_channel",
    create_type=False,
)
campaign_status = postgresql.ENUM(
    "draft",
    "active",
    "paused",
    "completed",
    name="campaign_status",
    create_type=False,
)
interaction_channel = postgresql.ENUM(
    "whatsapp",
    "email",
    "crm",
    "web",
    "phone",
    "system",
    name="interaction_channel",
    create_type=False,
)
interaction_direction = postgresql.ENUM(
    "inbound",
    "outbound",
    "internal",
    name="interaction_direction",
    create_type=False,
)
interaction_type = postgresql.ENUM(
    "inbound_message",
    "outbound_message",
    "meeting_scheduled",
    "link_clicked",
    "demo_requested",
    "pricing_discussion",
    "objection",
    "unsubscribe",
    "email_opened",
    "email_clicked",
    "call_logged",
    "note",
    "payment_received",
    name="interaction_type",
    create_type=False,
)
automation_action = postgresql.ENUM(
    "send_message",
    "create_alert",
    "log_event",
    name="automation_action",
    create_type=False,
)
automation_event_type = postgresql.ENUM(
    "rule_triggered",
    "message_sent",
    "alert_created",
    "event_logged",
    name="automation_event_type",
    create_type=False,
)
automation_event_status = postgresql.ENUM(
    "pending",
    "executed",
    "skipped",
    "failed",
    name="automation_event_status",
    create_type=False,
)


def upgrade() -> None:
    bind = op.get_bind()

    lead_source.create(bind, checkfirst=True)
    lead_status.create(bind, checkfirst=True)
    campaign_channel.create(bind, checkfirst=True)
    campaign_status.create(bind, checkfirst=True)
    interaction_channel.create(bind, checkfirst=True)
    interaction_direction.create(bind, checkfirst=True)
    interaction_type.create(bind, checkfirst=True)
    automation_action.create(bind, checkfirst=True)
    automation_event_type.create(bind, checkfirst=True)
    automation_event_status.create(bind, checkfirst=True)

    op.create_table(
        "campaigns",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("slug", sa.String(length=120), nullable=False),
        sa.Column("channel", campaign_channel, nullable=False),
        sa.Column("status", campaign_status, nullable=False),
        sa.Column("budget", sa.Float(), nullable=False),
        sa.Column("goals", sa.JSON(), nullable=False),
        sa.Column("metadata", sa.JSON(), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug"),
    )
    op.create_index("ix_campaigns_channel", "campaigns", ["channel"], unique=False)
    op.create_index("ix_campaigns_status", "campaigns", ["status"], unique=False)

    op.create_table(
        "leads",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("company_name", sa.String(length=255), nullable=True),
        sa.Column("email", sa.String(length=255), nullable=True),
        sa.Column("phone", sa.String(length=64), nullable=True),
        sa.Column("source", lead_source, nullable=False),
        sa.Column("status", lead_status, nullable=False),
        sa.Column("campaign_id", sa.Uuid(), nullable=True),
        sa.Column("score", sa.Integer(), nullable=False),
        sa.Column("score_reasoning", sa.JSON(), nullable=False),
        sa.Column("behavior_summary", sa.JSON(), nullable=False),
        sa.Column("recommended_next_step", sa.Text(), nullable=True),
        sa.Column("expected_value", sa.Float(), nullable=False),
        sa.Column("owner", sa.String(length=128), nullable=True),
        sa.Column("tags", sa.JSON(), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("metadata", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_contacted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_interaction_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["campaign_id"], ["campaigns.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_leads_campaign_id", "leads", ["campaign_id"], unique=False)
    op.create_index("ix_leads_created_at", "leads", ["created_at"], unique=False)
    op.create_index("ix_leads_email", "leads", ["email"], unique=False)
    op.create_index("ix_leads_phone", "leads", ["phone"], unique=False)
    op.create_index("ix_leads_source", "leads", ["source"], unique=False)
    op.create_index("ix_leads_status", "leads", ["status"], unique=False)

    op.create_table(
        "interactions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("lead_id", sa.Uuid(), nullable=False),
        sa.Column("channel", interaction_channel, nullable=False),
        sa.Column("direction", interaction_direction, nullable=False),
        sa.Column("kind", interaction_type, nullable=False),
        sa.Column("subject", sa.String(length=255), nullable=True),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("sentiment", sa.Float(), nullable=False),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("metadata", sa.JSON(), nullable=False),
        sa.ForeignKeyConstraint(["lead_id"], ["leads.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_interactions_channel", "interactions", ["channel"], unique=False)
    op.create_index("ix_interactions_kind", "interactions", ["kind"], unique=False)
    op.create_index("ix_interactions_lead_id", "interactions", ["lead_id"], unique=False)
    op.create_index("ix_interactions_occurred_at", "interactions", ["occurred_at"], unique=False)

    op.create_table(
        "sales",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("lead_id", sa.Uuid(), nullable=False),
        sa.Column("campaign_id", sa.Uuid(), nullable=True),
        sa.Column("amount", sa.Float(), nullable=False),
        sa.Column("currency", sa.String(length=8), nullable=False),
        sa.Column("stage", sa.String(length=64), nullable=False),
        sa.Column("closed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("metadata", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["campaign_id"], ["campaigns.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["lead_id"], ["leads.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_sales_campaign_id", "sales", ["campaign_id"], unique=False)
    op.create_index("ix_sales_closed_at", "sales", ["closed_at"], unique=False)
    op.create_index("ix_sales_lead_id", "sales", ["lead_id"], unique=False)

    op.create_table(
        "automation_events",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("lead_id", sa.Uuid(), nullable=True),
        sa.Column("event_type", automation_event_type, nullable=False),
        sa.Column("rule_name", sa.String(length=120), nullable=False),
        sa.Column("action", automation_action, nullable=False),
        sa.Column("status", automation_event_status, nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("requires_human_review", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("executed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["lead_id"], ["leads.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_automation_events_created_at", "automation_events", ["created_at"], unique=False)
    op.create_index("ix_automation_events_lead_id", "automation_events", ["lead_id"], unique=False)
    op.create_index("ix_automation_events_status", "automation_events", ["status"], unique=False)


def downgrade() -> None:
    bind = op.get_bind()

    op.drop_index("ix_automation_events_status", table_name="automation_events")
    op.drop_index("ix_automation_events_lead_id", table_name="automation_events")
    op.drop_index("ix_automation_events_created_at", table_name="automation_events")
    op.drop_table("automation_events")

    op.drop_index("ix_sales_lead_id", table_name="sales")
    op.drop_index("ix_sales_closed_at", table_name="sales")
    op.drop_index("ix_sales_campaign_id", table_name="sales")
    op.drop_table("sales")

    op.drop_index("ix_interactions_occurred_at", table_name="interactions")
    op.drop_index("ix_interactions_lead_id", table_name="interactions")
    op.drop_index("ix_interactions_kind", table_name="interactions")
    op.drop_index("ix_interactions_channel", table_name="interactions")
    op.drop_table("interactions")

    op.drop_index("ix_leads_status", table_name="leads")
    op.drop_index("ix_leads_source", table_name="leads")
    op.drop_index("ix_leads_phone", table_name="leads")
    op.drop_index("ix_leads_email", table_name="leads")
    op.drop_index("ix_leads_created_at", table_name="leads")
    op.drop_index("ix_leads_campaign_id", table_name="leads")
    op.drop_table("leads")

    op.drop_index("ix_campaigns_status", table_name="campaigns")
    op.drop_index("ix_campaigns_channel", table_name="campaigns")
    op.drop_table("campaigns")

    automation_event_status.drop(bind, checkfirst=True)
    automation_event_type.drop(bind, checkfirst=True)
    automation_action.drop(bind, checkfirst=True)
    interaction_type.drop(bind, checkfirst=True)
    interaction_direction.drop(bind, checkfirst=True)
    interaction_channel.drop(bind, checkfirst=True)
    campaign_status.drop(bind, checkfirst=True)
    campaign_channel.drop(bind, checkfirst=True)
    lead_status.drop(bind, checkfirst=True)
    lead_source.drop(bind, checkfirst=True)
