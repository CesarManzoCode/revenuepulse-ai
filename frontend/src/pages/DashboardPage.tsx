import { AlertTriangle, ChartColumnIncreasing, HandCoins, Sparkles } from "lucide-react";

import { useOverview, useRevenueAttribution } from "@/api/hooks";
import { MetricCard } from "@/components/common/MetricCard";
import { SectionCard } from "@/components/common/SectionCard";
import { Table } from "@/components/common/Table";
import { RevenueTrendChart } from "@/components/charts/RevenueTrendChart";
import { StageDistributionChart } from "@/components/charts/StageDistributionChart";
import { formatCompactCurrency, formatCurrency } from "@/lib/format";

export function DashboardPage() {
  const overviewQuery = useOverview();
  const attributionQuery = useRevenueAttribution();

  if (overviewQuery.isLoading || attributionQuery.isLoading) {
    return <div className="text-sm text-slate-500">Loading revenue operations snapshot…</div>;
  }

  const overview = overviewQuery.data!;
  const attribution = attributionQuery.data ?? [];

  return (
    <div className="space-y-6">
      <div className="grid gap-4 xl:grid-cols-4">
        <MetricCard
          label="Won revenue"
          value={formatCompactCurrency(overview.won_revenue)}
          hint="Closed-won revenue attributed to seeded and live activity."
          icon={<HandCoins className="h-5 w-5" />}
        />
        <MetricCard
          label="Hot leads"
          value={String(overview.hot_leads)}
          hint="Score above hot-lead threshold and ready for immediate routing."
          icon={<Sparkles className="h-5 w-5" />}
        />
        <MetricCard
          label="Open opportunities"
          value={String(overview.open_opportunities)}
          hint="Qualified, opportunity, or proposal-stage pipeline."
          icon={<ChartColumnIncreasing className="h-5 w-5" />}
        />
        <MetricCard
          label="Follow-ups overdue"
          value={String(overview.followups_overdue)}
          hint="Active leads that exceeded the SLA without fresh outbound touch."
          icon={<AlertTriangle className="h-5 w-5" />}
        />
      </div>

      <div className="page-grid">
        <SectionCard
          title="Revenue trend"
          subtitle="Weekly closed-won revenue across the current pipeline snapshot."
        >
          <RevenueTrendChart points={overview.revenue_trend} />
        </SectionCard>

        <SectionCard title="Lifecycle mix" subtitle="Current lead distribution by status.">
          <StageDistributionChart distribution={overview.stage_distribution} />
        </SectionCard>
      </div>

      <div className="page-grid">
        <SectionCard
          title="Revenue attribution"
          subtitle="Revenue, deal volume, and share by channel and campaign."
        >
          <Table
            rows={attribution}
            columns={[
              { key: "source", header: "Source", cell: (row) => row.source.replaceAll("_", " ") },
              { key: "campaign", header: "Campaign", cell: (row) => row.campaign_name },
              { key: "revenue", header: "Revenue", cell: (row) => formatCurrency(row.revenue) },
              { key: "deals", header: "Deals", cell: (row) => row.deals },
              { key: "share", header: "Share", cell: (row) => `${row.revenue_share_pct}%` }
            ]}
          />
        </SectionCard>

        <SectionCard title="Channel mix" subtitle="Volume of leads by acquisition source.">
          <div className="space-y-4">
            {Object.entries(overview.channel_mix).map(([channel, count]) => (
              <div key={channel}>
                <div className="mb-1 flex items-center justify-between text-sm">
                  <span className="font-medium text-slate-700">{channel.replaceAll("_", " ")}</span>
                  <span className="text-slate-500">{count}</span>
                </div>
                <div className="h-3 rounded-full bg-slate-100">
                  <div
                    className="h-3 rounded-full bg-sky-500"
                    style={{ width: `${(count / Math.max(...Object.values(overview.channel_mix))) * 100}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </SectionCard>
      </div>
    </div>
  );
}
