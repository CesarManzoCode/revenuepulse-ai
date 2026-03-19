from __future__ import annotations

from dataclasses import asdict
from datetime import datetime, timedelta, timezone

import pandas as pd

from app.use_cases.dto import CampaignPerformanceRecord, LifecycleMetrics, OverviewMetrics, RevenueAttributionRecord


class PandasAnalyticsEngine:
    """Build analytics payloads from domain entities using pandas."""

    def _frame(self, entities: list) -> pd.DataFrame:
        if not entities:
            return pd.DataFrame()
        return pd.DataFrame([asdict(entity) for entity in entities])

    def build_overview(self, *, leads: list, interactions: list, sales: list, automation_events: list) -> OverviewMetrics:
        leads_df = self._frame(leads)
        interactions_df = self._frame(interactions)
        sales_df = self._frame(sales)
        automation_df = self._frame(automation_events)
        now = datetime.now(timezone.utc)

        total_leads = int(len(leads_df))
        hot_leads = int((leads_df.get("score", pd.Series(dtype=int)) >= 78).sum()) if not leads_df.empty else 0
        open_opportunities = (
            int(leads_df["status"].isin(["opportunity", "proposal", "qualified"]).sum()) if not leads_df.empty else 0
        )
        won_revenue = float(sales_df["amount"].sum()) if not sales_df.empty else 0.0
        average_score = round(float(leads_df["score"].mean()), 2) if not leads_df.empty else 0.0

        if not leads_df.empty:
            leads_df["last_touch"] = leads_df["last_interaction_at"].where(
                leads_df["last_interaction_at"].notna(),
                leads_df["created_at"],
            )
            leads_df["hours_since_touch"] = leads_df["last_touch"].apply(
                lambda value: (now - pd.Timestamp(value).to_pydatetime()).total_seconds() / 3600
            )
            followups_overdue = int(
                leads_df[
                    leads_df["status"].isin(["engaged", "qualified", "opportunity", "proposal"])
                    & (leads_df["hours_since_touch"] >= 72)
                ].shape[0]
            )
            stage_distribution = (
                leads_df.groupby("status").size().sort_values(ascending=False).astype(int).to_dict()
            )
            channel_mix = leads_df.groupby("source").size().sort_values(ascending=False).astype(int).to_dict()
        else:
            followups_overdue = 0
            stage_distribution = {}
            channel_mix = {}

        if not sales_df.empty:
            closed_at = pd.to_datetime(sales_df["closed_at"], utc=True).dt.tz_localize(None)
            sales_df["week"] = closed_at.dt.to_period("W").astype(str)
            revenue_trend = (
                sales_df.groupby("week")["amount"].sum().tail(8).round(2).to_dict()
            )
        else:
            revenue_trend = {}

        active_alerts = (
            int(
                automation_df[
                    (automation_df["requires_human_review"] == True) & (automation_df["status"] == "pending")
                ].shape[0]
            )
            if not automation_df.empty
            else 0
        )

        return OverviewMetrics(
            total_leads=total_leads,
            hot_leads=hot_leads,
            open_opportunities=open_opportunities,
            won_revenue=round(won_revenue, 2),
            average_score=average_score,
            followups_overdue=followups_overdue,
            active_alerts=active_alerts,
            stage_distribution=stage_distribution,
            channel_mix=channel_mix,
            revenue_trend=revenue_trend,
        )

    def build_revenue_attribution(self, *, leads: list, sales: list, campaigns: list) -> list[RevenueAttributionRecord]:
        leads_df = self._frame(leads)
        sales_df = self._frame(sales)
        campaigns_df = self._frame(campaigns)
        if leads_df.empty or sales_df.empty:
            return []

        merged = sales_df.merge(leads_df[["id", "source", "campaign_id"]], left_on="lead_id", right_on="id", how="left")
        if not campaigns_df.empty:
            merged = merged.merge(
                campaigns_df[["id", "name"]],
                left_on="campaign_id_x",
                right_on="id",
                how="left",
                suffixes=("", "_campaign"),
            )
        else:
            merged["name"] = "Unassigned"

        total_revenue = float(merged["amount"].sum()) or 1.0
        grouped = (
            merged.groupby(["source", "name"], dropna=False)
            .agg(revenue=("amount", "sum"), deals=("id_x", "count"), avg_deal_size=("amount", "mean"))
            .reset_index()
            .sort_values("revenue", ascending=False)
        )

        return [
            RevenueAttributionRecord(
                source=str(row["source"]),
                campaign_name=str(row["name"]) if pd.notna(row["name"]) else "Unassigned",
                revenue=round(float(row["revenue"]), 2),
                deals=int(row["deals"]),
                average_deal_size=round(float(row["avg_deal_size"]), 2),
                revenue_share_pct=round(float(row["revenue"]) / total_revenue * 100, 2),
            )
            for _, row in grouped.iterrows()
        ]

    def build_lifecycle_metrics(self, *, leads: list, interactions: list, sales: list) -> LifecycleMetrics:
        leads_df = self._frame(leads)
        interactions_df = self._frame(interactions)
        sales_df = self._frame(sales)

        hours_to_first_response = []
        if not leads_df.empty and not interactions_df.empty:
            interaction_times = pd.to_datetime(interactions_df["occurred_at"])
            interactions_df = interactions_df.assign(occurred_at=interaction_times)
            for _, lead_row in leads_df.iterrows():
                lead_interactions = interactions_df[interactions_df["lead_id"] == lead_row["id"]]
                outbound = lead_interactions[lead_interactions["direction"] == "outbound"].sort_values("occurred_at")
                if not outbound.empty:
                    delta = outbound.iloc[0]["occurred_at"].to_pydatetime() - pd.Timestamp(lead_row["created_at"]).to_pydatetime()
                    hours_to_first_response.append(delta.total_seconds() / 3600)

        days_to_win = []
        if not sales_df.empty and not leads_df.empty:
            lookup = leads_df.set_index("id")
            for _, sale_row in sales_df.iterrows():
                lead_row = lookup.loc[sale_row["lead_id"]]
                delta = pd.Timestamp(sale_row["closed_at"]).to_pydatetime() - pd.Timestamp(lead_row["created_at"]).to_pydatetime()
                days_to_win.append(delta.total_seconds() / 86400)

        conversion_by_source: dict[str, float] = {}
        if not leads_df.empty:
            won_ids = set(sales_df["lead_id"].tolist()) if not sales_df.empty else set()
            grouped = leads_df.groupby("source")
            for source, group in grouped:
                if len(group) == 0:
                    conversion_by_source[str(source)] = 0.0
                else:
                    conversion_by_source[str(source)] = round(group["id"].isin(won_ids).mean() * 100, 2)

        lifecycle_stage_counts = (
            leads_df.groupby("status").size().sort_values(ascending=False).astype(int).to_dict() if not leads_df.empty else {}
        )

        stale_active_leads = 0
        if not leads_df.empty:
            now = datetime.now(timezone.utc)
            for _, row in leads_df.iterrows():
                if row["status"] in {"engaged", "qualified", "opportunity", "proposal"}:
                    last_touch = row["last_interaction_at"] or row["created_at"]
                    if (now - pd.Timestamp(last_touch).to_pydatetime()) >= timedelta(hours=72):
                        stale_active_leads += 1

        return LifecycleMetrics(
            average_hours_to_first_response=round(sum(hours_to_first_response) / len(hours_to_first_response), 2)
            if hours_to_first_response
            else 0.0,
            average_days_to_win=round(sum(days_to_win) / len(days_to_win), 2) if days_to_win else 0.0,
            stale_active_leads=stale_active_leads,
            conversion_rate_by_source=conversion_by_source,
            lifecycle_stage_counts=lifecycle_stage_counts,
        )

    def build_campaign_performance(self, *, campaigns: list, leads: list, sales: list) -> list[CampaignPerformanceRecord]:
        campaigns_df = self._frame(campaigns)
        leads_df = self._frame(leads)
        sales_df = self._frame(sales)
        if campaigns_df.empty:
            return []

        records: list[CampaignPerformanceRecord] = []
        for _, campaign in campaigns_df.iterrows():
            lead_slice = leads_df[leads_df["campaign_id"] == campaign["id"]] if not leads_df.empty else pd.DataFrame()
            lead_ids = lead_slice["id"].tolist() if not lead_slice.empty else []
            sales_slice = sales_df[sales_df["campaign_id"] == campaign["id"]] if not sales_df.empty else pd.DataFrame()
            revenue = float(sales_slice["amount"].sum()) if not sales_slice.empty else 0.0
            won_count = int(len(sales_slice))
            qualified_count = (
                int(lead_slice["status"].isin(["qualified", "opportunity", "proposal", "won"]).sum())
                if not lead_slice.empty
                else 0
            )
            total_leads = int(len(lead_slice))
            pipeline_value = float(lead_slice["expected_value"].sum()) if not lead_slice.empty else 0.0
            roi = ((revenue - float(campaign["budget"])) / float(campaign["budget"]) * 100) if float(campaign["budget"]) else 0.0
            conversion_rate = (won_count / total_leads * 100) if total_leads else 0.0
            records.append(
                CampaignPerformanceRecord(
                    campaign_id=campaign["id"],
                    name=str(campaign["name"]),
                    channel=str(campaign["channel"]),
                    status=str(campaign["status"]),
                    budget=round(float(campaign["budget"]), 2),
                    leads=total_leads,
                    qualified_leads=qualified_count,
                    won_deals=won_count,
                    revenue=round(revenue, 2),
                    pipeline_value=round(pipeline_value, 2),
                    conversion_rate=round(conversion_rate, 2),
                    roi_pct=round(roi, 2),
                )
            )
        return sorted(records, key=lambda item: item.revenue, reverse=True)
