import { useCampaignPerformance, useCampaigns, useLifecycleMetrics } from "@/api/hooks";
import { Badge } from "@/components/common/Badge";
import { SectionCard } from "@/components/common/SectionCard";
import { Table } from "@/components/common/Table";
import { formatCompactCurrency, formatCurrency } from "@/lib/format";

export function CampaignsPage() {
  const campaignsQuery = useCampaigns();
  const performanceQuery = useCampaignPerformance();
  const lifecycleQuery = useLifecycleMetrics();

  return (
    <div className="space-y-6">
      <div className="grid gap-4 xl:grid-cols-3">
        {(campaignsQuery.data ?? []).slice(0, 3).map((campaign) => (
          <div key={campaign.id} className="card-surface p-5">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">{campaign.channel}</p>
                <p className="mt-2 text-lg font-semibold text-slate-950">{campaign.name}</p>
              </div>
              <Badge tone="blue">{campaign.status}</Badge>
            </div>
            <p className="mt-3 text-sm text-slate-500">
              Budget {formatCurrency(campaign.budget)} · Started {new Date(campaign.started_at).toLocaleDateString()}
            </p>
          </div>
        ))}
      </div>

      <div className="page-grid">
        <SectionCard
          title="Campaign performance"
          subtitle="Revenue, pipeline, ROI, and conversion rate by campaign."
        >
          <Table
            rows={performanceQuery.data ?? []}
            columns={[
              { key: "name", header: "Campaign", cell: (row) => row.name },
              { key: "channel", header: "Channel", cell: (row) => row.channel },
              { key: "budget", header: "Budget", cell: (row) => formatCurrency(row.budget) },
              { key: "revenue", header: "Revenue", cell: (row) => formatCurrency(row.revenue) },
              { key: "pipeline", header: "Pipeline", cell: (row) => formatCompactCurrency(row.pipeline_value) },
              { key: "roi", header: "ROI", cell: (row) => `${row.roi_pct}%` }
            ]}
          />
        </SectionCard>

        <SectionCard title="Lifecycle benchmark" subtitle="Channel conversion and responsiveness context.">
          {!lifecycleQuery.data ? null : (
            <div className="space-y-4">
              <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
                <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                  Average first response
                </p>
                <p className="mt-2 text-3xl font-semibold text-slate-950">
                  {lifecycleQuery.data.average_hours_to_first_response}h
                </p>
              </div>
              <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
                <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Average days to win</p>
                <p className="mt-2 text-3xl font-semibold text-slate-950">
                  {lifecycleQuery.data.average_days_to_win}d
                </p>
              </div>

              <div>
                <p className="mb-3 text-xs font-semibold uppercase tracking-wide text-slate-500">
                  Conversion by source
                </p>
                <div className="space-y-3">
                  {Object.entries(lifecycleQuery.data.conversion_rate_by_source).map(([source, rate]) => (
                    <div key={source}>
                      <div className="mb-1 flex items-center justify-between text-sm">
                        <span>{source.replaceAll("_", " ")}</span>
                        <span>{rate}%</span>
                      </div>
                      <div className="h-2 rounded-full bg-slate-100">
                        <div className="h-2 rounded-full bg-violet-500" style={{ width: `${rate}%` }} />
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </SectionCard>
      </div>
    </div>
  );
}
