from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
from math import log1p

import numpy as np

from app.domain.entities import (
    AutomationInstruction,
    BehaviorInsights,
    Interaction,
    Lead,
    LeadScoreBreakdown,
    MessageRecommendation,
)
from app.domain.enums import (
    AutomationAction,
    InteractionChannel,
    InteractionDirection,
    InteractionType,
    LeadSource,
    LeadStatus,
)
from app.domain.repositories import LLMProvider


POSITIVE_TERMS = {
    "demo": "Requested a demo",
    "pricing": "Asked about pricing",
    "quote": "Requested a quote",
    "pilot": "Mentioned a pilot",
    "rollout": "Mentioned rollout timing",
    "budget": "Confirmed budget ownership",
    "contract": "Talked about contract details",
    "integration": "Asked about integration depth",
}

RISK_TERMS = {
    "later": "Asked to revisit later",
    "no budget": "Budget objection",
    "not interested": "Expressed low intent",
    "unsubscribe": "Requested to opt out",
    "competitor": "Mentioned competitor lock-in",
    "stuck": "Implementation concern",
}


class LeadScoringService:
    """Scores leads using a blend of heuristics and historical context."""

    source_weight = {
        LeadSource.REFERRAL: 0.92,
        LeadSource.WHATSAPP: 0.82,
        LeadSource.EMAIL: 0.73,
        LeadSource.WEBSITE_FORM: 0.68,
        LeadSource.CRM_SYNC: 0.58,
        LeadSource.CSV_IMPORT: 0.42,
    }

    def evaluate(
        self,
        lead: Lead,
        interactions: list[Interaction],
        *,
        historical_conversion_rate: float | None = None,
        campaign_revenue_factor: float | None = None,
    ) -> LeadScoreBreakdown:
        now = datetime.now(timezone.utc)
        inbound = [item for item in interactions if item.direction == InteractionDirection.INBOUND]
        recent = [item for item in interactions if (now - item.occurred_at).days <= 7]
        positive_intent = [
            item for item in interactions if item.kind in {InteractionType.DEMO_REQUESTED, InteractionType.PRICING_DISCUSSION}
        ]
        negative_events = [
            item for item in interactions if item.kind in {InteractionType.UNSUBSCRIBE, InteractionType.OBJECTION}
        ]

        hours_since_touch = (
            (now - lead.last_interaction_at).total_seconds() / 3600
            if lead.last_interaction_at
            else (now - lead.created_at).total_seconds() / 3600
        )

        source_component = self.source_weight.get(lead.source, 0.5) * 24
        engagement_component = min(log1p(len(inbound) * 2 + len(recent) + len(positive_intent) * 4) * 8.5, 26)
        sentiment_values = np.array([item.sentiment for item in interactions], dtype=float) if interactions else np.array([0.0])
        sentiment_component = float(np.clip(((sentiment_values.mean() + 1) / 2) * 12, 0, 12))
        recency_component = float(np.exp(-hours_since_touch / 120) * 10)
        expected_value = lead.metadata.get("budget_estimate", lead.expected_value or 0)
        commercial_component = min(log1p(max(float(expected_value), 0.0)) / log1p(50000) * 18, 18)
        history_component = min((historical_conversion_rate or 0.0) * 16, 16)
        campaign_component = min((campaign_revenue_factor or 0.0) * 8, 8)
        friction_penalty = min(len(negative_events) * 6 + (15 if any(i.kind == InteractionType.UNSUBSCRIBE for i in negative_events) else 0), 22)

        raw_score = (
            source_component
            + engagement_component
            + sentiment_component
            + recency_component
            + commercial_component
            + history_component
            + campaign_component
            - friction_penalty
        )
        score = int(np.clip(round(raw_score), 0, 100))

        reasons: list[str] = []
        if positive_intent:
            reasons.append("High-intent interactions detected (demo or pricing discussion).")
        if hours_since_touch <= 24:
            reasons.append("Lead engaged within the last 24 hours.")
        if expected_value and expected_value >= 10000:
            reasons.append("Estimated deal size indicates meaningful revenue potential.")
        if historical_conversion_rate and historical_conversion_rate >= 0.2:
            reasons.append("Channel/campaign history shows above-average conversion.")
        if negative_events:
            reasons.append("Negative signals reduce urgency and confidence.")

        next_actions = self._next_actions(score, lead, interactions)

        return LeadScoreBreakdown(
            score=score,
            components={
                "source": round(source_component, 2),
                "engagement": round(engagement_component, 2),
                "sentiment": round(sentiment_component, 2),
                "recency": round(recency_component, 2),
                "commercial": round(commercial_component, 2),
                "historical": round(history_component, 2),
                "campaign": round(campaign_component, 2),
                "friction_penalty": round(friction_penalty, 2),
            },
            reasons=reasons or ["Scored from blended source quality, behavior, and expected revenue."],
            next_best_actions=next_actions,
        )

    def _next_actions(self, score: int, lead: Lead, interactions: list[Interaction]) -> list[str]:
        if score >= 85:
            return ["Schedule a discovery call within 2 hours", "Route to account executive"]
        if score >= 70:
            return ["Send tailored ROI message", "Follow up within the same business day"]
        if score >= 50:
            return ["Send nurture content", "Monitor for buying signals"]
        if lead.status == LeadStatus.DORMANT:
            return ["Attempt reactivation with concise value proposition"]
        if not interactions:
            return ["Initiate first-touch outreach with channel-specific personalization"]
        return ["Keep lead in nurture sequence", "Review automation cadence"]


class BehaviorAnalyzer:
    """Extracts buying signals, risk patterns, and urgency from interaction history."""

    def analyze(self, lead: Lead, interactions: list[Interaction]) -> BehaviorInsights:
        now = datetime.now(timezone.utc)
        channel_counter = Counter(item.channel.value for item in interactions if item.direction != InteractionDirection.INTERNAL)
        dominant_channel = channel_counter.most_common(1)[0][0] if channel_counter else InteractionChannel.EMAIL.value

        last_touch = lead.last_interaction_at or lead.created_at
        days_since_touch = max((now - last_touch).days, 0)

        last_7_days = sum(1 for item in interactions if (now - item.occurred_at).days <= 7)
        last_30_days = sum(1 for item in interactions if (now - item.occurred_at).days <= 30)
        engagement_velocity = float(np.clip(last_7_days / max(last_30_days, 1), 0, 1.5))

        corpus = " ".join((item.content or "").lower() for item in interactions)
        buying_signals = [message for key, message in POSITIVE_TERMS.items() if key in corpus]
        risk_signals = [message for key, message in RISK_TERMS.items() if key in corpus]

        if any(item.kind == InteractionType.DEMO_REQUESTED for item in interactions):
            buying_signals.append("Requested a live product walkthrough")
        if any(item.kind == InteractionType.UNSUBSCRIBE for item in interactions):
            risk_signals.append("Unsubscribe behavior observed")

        likelihood = float(
            np.clip(
                (lead.score / 100) * 0.5
                + min(len(buying_signals), 4) * 0.08
                + engagement_velocity * 0.2
                - min(len(risk_signals), 3) * 0.12,
                0,
                1,
            )
        )
        urgency = float(
            np.clip(
                (1 / max(days_since_touch + 1, 1)) * 3
                + (0.2 * len(buying_signals))
                + (0.15 if lead.status in {LeadStatus.OPPORTUNITY, LeadStatus.PROPOSAL} else 0),
                0,
                1,
            )
        )

        return BehaviorInsights(
            dominant_channel=dominant_channel,
            engagement_velocity=round(engagement_velocity, 3),
            buying_signals=buying_signals,
            risk_signals=risk_signals,
            days_since_last_touch=days_since_touch,
            likelihood_to_convert=round(likelihood, 3),
            urgency=round(urgency, 3),
        )


class MessageRecommendationService:
    """Builds message recommendations and optionally refines them with an LLM provider."""

    def __init__(self, llm_provider: LLMProvider | None = None):
        self.llm_provider = llm_provider

    def recommend(
        self,
        lead: Lead,
        interactions: list[Interaction],
        behavior: BehaviorInsights,
        *,
        use_llm: bool = False,
    ) -> MessageRecommendation:
        preferred_channel = behavior.dominant_channel
        if preferred_channel == InteractionChannel.WHATSAPP.value and not lead.phone:
            preferred_channel = InteractionChannel.EMAIL.value
        if preferred_channel == InteractionChannel.EMAIL.value and not lead.email and lead.phone:
            preferred_channel = InteractionChannel.WHATSAPP.value

        company = lead.company_name or "your team"
        pain_hint = behavior.buying_signals[0] if behavior.buying_signals else "your growth priorities"
        if lead.status in {LeadStatus.OPPORTUNITY, LeadStatus.PROPOSAL}:
            subject = f"Next step for {company}'s rollout plan"
            body = (
                f"Hi {lead.full_name}, based on our recent conversations about {pain_hint.lower()}, "
                "I pulled together the rollout path, ROI assumptions, and implementation checkpoints "
                "that typically help teams move faster. Would a 20-minute alignment session tomorrow work?"
            )
            rationale = "Lead is late-stage and should receive a conversion-focused message."
            confidence = 0.89
        elif behavior.days_since_last_touch >= 3:
            subject = f"Quick follow-up for {company}"
            body = (
                f"Hi {lead.full_name}, circling back with a concise recommendation tailored to {company}. "
                "Teams at a similar stage usually unblock next steps by validating integration effort and timeline first. "
                "Happy to send a one-page plan if useful."
            )
            rationale = "Lead has cooled off, so a low-friction re-engagement message is recommended."
            confidence = 0.81
        else:
            subject = f"Idea for improving pipeline velocity at {company}"
            body = (
                f"Hi {lead.full_name}, I noticed strong intent around {pain_hint.lower()}. "
                "We can usually surface measurable pipeline gains quickly by automating follow-ups, scoring hot leads, "
                "and routing conversion-ready opportunities to the right rep. Interested in a tailored benchmark?"
            )
            rationale = "Lead is active and should receive value-led messaging."
            confidence = 0.84

        if use_llm and self.llm_provider:
            prompt = (
                "Refine the following B2B sales message to be concise, confident, and specific. "
                "Preserve substance and avoid hype."
            )
            body = self.llm_provider.refine_message(
                prompt=prompt,
                context={
                    "lead_name": lead.full_name,
                    "company": company,
                    "subject": subject,
                    "body": body,
                    "signals": behavior.buying_signals,
                },
            )

        return MessageRecommendation(
            channel=preferred_channel,
            subject=subject,
            body=body,
            rationale=rationale,
            confidence=confidence,
        )


class AutomationRuleEngine:
    """Evaluates leads against automation rules and yields executable instructions."""

    def evaluate(
        self,
        lead: Lead,
        interactions: list[Interaction],
        behavior: BehaviorInsights,
        *,
        hot_lead_threshold: int,
        followup_hours: int,
    ) -> list[AutomationInstruction]:
        instructions: list[AutomationInstruction] = []
        outbound_touch = next(
            (
                item
                for item in sorted(interactions, key=lambda item: item.occurred_at, reverse=True)
                if item.direction == InteractionDirection.OUTBOUND
            ),
            None,
        )

        hours_since_outbound = None
        if outbound_touch:
            now = datetime.now(timezone.utc)
            hours_since_outbound = (now - outbound_touch.occurred_at).total_seconds() / 3600

        if lead.score >= hot_lead_threshold and lead.status in {
            LeadStatus.NEW,
            LeadStatus.ENGAGED,
            LeadStatus.QUALIFIED,
            LeadStatus.OPPORTUNITY,
        } and (hours_since_outbound is None or hours_since_outbound >= 6):
            instructions.append(
                AutomationInstruction(
                    rule_name="hot-lead-priority-outreach",
                    action=AutomationAction.SEND_MESSAGE,
                    description="Hot lead should receive personalized outreach quickly.",
                    payload={"priority": "high", "reason": "score_threshold"},
                )
            )

        if behavior.days_since_last_touch * 24 >= followup_hours and lead.status in {
            LeadStatus.ENGAGED,
            LeadStatus.QUALIFIED,
            LeadStatus.OPPORTUNITY,
            LeadStatus.PROPOSAL,
        }:
            instructions.append(
                AutomationInstruction(
                    rule_name="stalled-opportunity-follow-up",
                    action=AutomationAction.SEND_MESSAGE,
                    description="Lead is active in the pipeline but has gone stale.",
                    payload={"priority": "medium", "reason": "stale_lead"},
                )
            )

        if behavior.risk_signals and lead.score >= 40:
            instructions.append(
                AutomationInstruction(
                    rule_name="human-review-risk-escalation",
                    action=AutomationAction.CREATE_ALERT,
                    description="Behavioral risk signals require human review.",
                    payload={"risk_signals": behavior.risk_signals},
                    requires_human_review=True,
                )
            )

        if not instructions:
            instructions.append(
                AutomationInstruction(
                    rule_name="automation-audit-log",
                    action=AutomationAction.LOG_EVENT,
                    description="Lead evaluated with no action required.",
                    payload={"score": lead.score, "urgency": behavior.urgency},
                )
            )

        return instructions
