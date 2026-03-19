from __future__ import annotations

import json
from io import BytesIO

import pandas as pd

from app.domain.enums import LeadSource
from app.use_cases.dto import CreateLeadCommand


class CSVLeadImporter:
    """Converts CRM / CSV files into application commands."""

    def parse(self, content: bytes, *, default_source: LeadSource = LeadSource.CSV_IMPORT) -> list[CreateLeadCommand]:
        frame = pd.read_csv(BytesIO(content))
        commands: list[CreateLeadCommand] = []

        for row in frame.fillna("").to_dict(orient="records"):
            tags = [tag.strip() for tag in str(row.get("tags", "")).split("|") if tag.strip()]
            metadata_value = row.get("metadata_json", "{}")
            metadata = json.loads(metadata_value) if metadata_value else {}
            commands.append(
                CreateLeadCommand(
                    full_name=str(row.get("full_name", "")).strip(),
                    company_name=str(row.get("company_name", "")).strip() or None,
                    email=str(row.get("email", "")).strip() or None,
                    phone=str(row.get("phone", "")).strip() or None,
                    source=LeadSource(str(row.get("source") or default_source.value)),
                    campaign_slug=str(row.get("campaign_slug", "")).strip() or None,
                    expected_value=float(row.get("expected_value") or 0.0),
                    owner=str(row.get("owner", "")).strip() or None,
                    tags=tags,
                    notes=str(row.get("notes", "")).strip() or None,
                    metadata=metadata,
                )
            )
        return commands
