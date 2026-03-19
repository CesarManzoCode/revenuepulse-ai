from __future__ import annotations

import csv
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from app.core.dependencies import build_campaign_service, build_lead_service
from app.core.db import engine
from app.infrastructure.db.models import Base
from app.use_cases.dto import AddInteractionCommand, CreateCampaignCommand, CreateLeadCommand, CreateSaleCommand
from app.domain.enums import (
    CampaignChannel,
    CampaignStatus,
    InteractionChannel,
    InteractionDirection,
    InteractionType,
    LeadSource,
)

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
UTC = ZoneInfo("UTC")


def parse_dt(value: str):
    return datetime.fromisoformat(value).astimezone(UTC) if value else None


def read_csv(name: str):
    with (DATA_DIR / name).open("r", encoding="utf-8") as file_handle:
        return list(csv.DictReader(file_handle))


def main() -> None:
    Base.metadata.create_all(bind=engine)

    campaign_service = build_campaign_service()
    lead_service = build_lead_service()

    campaigns_by_slug = {}
    for row in read_csv("demo_campaigns.csv"):
        campaign = campaign_service.create_campaign(
            CreateCampaignCommand(
                name=row["name"],
                slug=row["slug"],
                channel=CampaignChannel(row["channel"]),
                status=CampaignStatus(row["status"]),
                budget=float(row["budget"]),
                goals=json.loads(row["goals_json"]),
                metadata=json.loads(row["metadata_json"]),
                started_at=parse_dt(row["started_at"]),
                ended_at=parse_dt(row["ended_at"]) if row["ended_at"] else None,
            )
        )
        campaigns_by_slug[row["slug"]] = campaign

    leads_by_email = {}
    for row in read_csv("demo_leads.csv"):
        lead = lead_service.create_lead(
            CreateLeadCommand(
                full_name=row["full_name"],
                company_name=row["company_name"] or None,
                email=row["email"] or None,
                phone=row["phone"] or None,
                source=LeadSource(row["source"]),
                campaign_slug=row["campaign_slug"] or None,
                expected_value=float(row["expected_value"] or 0.0),
                owner=row["owner"] or None,
                tags=[part.strip() for part in row["tags"].split("|") if part.strip()],
                notes=row["notes"] or None,
                metadata=json.loads(row["metadata_json"]),
            )
        )
        leads_by_email[row["email"]] = lead

    for row in read_csv("demo_interactions.csv"):
        lead = leads_by_email[row["lead_email"]]
        lead_service.add_interaction(
            AddInteractionCommand(
                lead_id=lead.id,
                channel=InteractionChannel(row["channel"]),
                direction=InteractionDirection(row["direction"]),
                kind=InteractionType(row["kind"]),
                subject=row["subject"] or None,
                content=row["content"],
                sentiment=float(row["sentiment"]),
                occurred_at=parse_dt(row["occurred_at"]),
                metadata=json.loads(row["metadata_json"]),
            )
        )

    for row in read_csv("demo_sales.csv"):
        lead = leads_by_email[row["lead_email"]]
        campaign = campaigns_by_slug.get(row["campaign_slug"]) if row["campaign_slug"] else None
        lead_service.create_sale(
            CreateSaleCommand(
                lead_id=lead.id,
                amount=float(row["amount"]),
                currency=row["currency"],
                stage=row["stage"],
                campaign_id=campaign.id if campaign else None,
                closed_at=parse_dt(row["closed_at"]),
                metadata=json.loads(row["metadata_json"]),
            )
        )

    print("Seed complete: campaigns, leads, interactions, and sales loaded.")


if __name__ == "__main__":
    main()
