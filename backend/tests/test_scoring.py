from __future__ import annotations

from app.domain.enums import InteractionType, LeadSource
from app.domain.services import LeadScoringService


def test_scoring_prioritizes_high_intent_signals(build_lead, build_interaction):
    lead = build_lead(source=LeadSource.WHATSAPP)
    interactions = [
        build_interaction(kind=InteractionType.DEMO_REQUESTED, content="Need a demo and pricing this week.", sentiment=0.95),
        build_interaction(kind=InteractionType.PRICING_DISCUSSION, content="Budget approved.", sentiment=0.85),
    ]

    score = LeadScoringService().evaluate(
        lead,
        interactions,
        historical_conversion_rate=0.24,
        campaign_revenue_factor=0.5,
    )

    assert score.score >= 75
    assert any("High-intent" in reason for reason in score.reasons)
    assert score.components["engagement"] > 0
