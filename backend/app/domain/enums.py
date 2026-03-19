from __future__ import annotations

from enum import Enum


class LeadSource(str, Enum):
    WHATSAPP = "whatsapp"
    EMAIL = "email"
    CSV_IMPORT = "csv_import"
    CRM_SYNC = "crm_sync"
    REFERRAL = "referral"
    WEBSITE_FORM = "website_form"


class LeadStatus(str, Enum):
    NEW = "new"
    ENGAGED = "engaged"
    QUALIFIED = "qualified"
    OPPORTUNITY = "opportunity"
    PROPOSAL = "proposal"
    WON = "won"
    LOST = "lost"
    DORMANT = "dormant"


class CampaignChannel(str, Enum):
    EMAIL = "email"
    WHATSAPP = "whatsapp"
    CRM = "crm"
    PAID_ADS = "paid_ads"
    PARTNER = "partner"
    OUTBOUND_SALES = "outbound_sales"


class CampaignStatus(str, Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"


class InteractionChannel(str, Enum):
    WHATSAPP = "whatsapp"
    EMAIL = "email"
    CRM = "crm"
    WEB = "web"
    PHONE = "phone"
    SYSTEM = "system"


class InteractionDirection(str, Enum):
    INBOUND = "inbound"
    OUTBOUND = "outbound"
    INTERNAL = "internal"


class InteractionType(str, Enum):
    INBOUND_MESSAGE = "inbound_message"
    OUTBOUND_MESSAGE = "outbound_message"
    MEETING_SCHEDULED = "meeting_scheduled"
    LINK_CLICKED = "link_clicked"
    DEMO_REQUESTED = "demo_requested"
    PRICING_DISCUSSION = "pricing_discussion"
    OBJECTION = "objection"
    UNSUBSCRIBE = "unsubscribe"
    EMAIL_OPENED = "email_opened"
    EMAIL_CLICKED = "email_clicked"
    CALL_LOGGED = "call_logged"
    NOTE = "note"
    PAYMENT_RECEIVED = "payment_received"


class AutomationAction(str, Enum):
    SEND_MESSAGE = "send_message"
    CREATE_ALERT = "create_alert"
    LOG_EVENT = "log_event"


class AutomationEventType(str, Enum):
    RULE_TRIGGERED = "rule_triggered"
    MESSAGE_SENT = "message_sent"
    ALERT_CREATED = "alert_created"
    EVENT_LOGGED = "event_logged"


class AutomationEventStatus(str, Enum):
    PENDING = "pending"
    EXECUTED = "executed"
    SKIPPED = "skipped"
    FAILED = "failed"
