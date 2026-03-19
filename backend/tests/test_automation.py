from __future__ import annotations

from app.domain.enums import LeadStatus
from app.domain.services import AutomationRuleEngine, BehaviorAnalyzer


def test_rule_engine_creates_outreach_for_hot_lead(build_lead, build_interaction):
    lead = build_lead(score=86, status=LeadStatus.QUALIFIED)
    interactions = [build_interaction()]
    behavior = BehaviorAnalyzer().analyze(lead, interactions)

    actions = AutomationRuleEngine().evaluate(
        lead,
        interactions,
        behavior,
        hot_lead_threshold=78,
        followup_hours=72,
    )

    assert any(action.action.value == "send_message" for action in actions)


def test_rule_engine_escalates_risk_signals(build_lead, build_interaction):
    lead = build_lead(score=62, status=LeadStatus.ENGAGED)
    risky = build_interaction(content="We have no budget right now and may revisit later.")
    behavior = BehaviorAnalyzer().analyze(lead, [risky])

    actions = AutomationRuleEngine().evaluate(
        lead,
        [risky],
        behavior,
        hot_lead_threshold=78,
        followup_hours=72,
    )

    assert any(action.requires_human_review for action in actions)
