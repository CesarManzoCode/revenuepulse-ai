from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from app.domain.entities import Interaction, Lead
from app.domain.enums import InteractionChannel, InteractionDirection, InteractionType, LeadSource, LeadStatus


@pytest.fixture
def build_lead():
    def _build_lead(**overrides):
        lead = Lead(
            full_name="Test Lead",
            company_name="Acme Corp",
            email="lead@example.com",
            source=LeadSource.EMAIL,
            status=LeadStatus.NEW,
            expected_value=15000,
            created_at=datetime.now(timezone.utc) - timedelta(days=2),
        )
        for key, value in overrides.items():
            setattr(lead, key, value)
        return lead

    return _build_lead


@pytest.fixture
def build_interaction():
    def _build_interaction(**overrides):
        interaction = Interaction(
            channel=InteractionChannel.EMAIL,
            direction=InteractionDirection.INBOUND,
            kind=InteractionType.INBOUND_MESSAGE,
            content="Interested in pricing and rollout timeline.",
            sentiment=0.7,
            occurred_at=datetime.now(timezone.utc) - timedelta(hours=4),
        )
        for key, value in overrides.items():
            setattr(interaction, key, value)
        return interaction

    return _build_interaction
