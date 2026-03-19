import { Search } from "lucide-react";

import { useLeadDetail, useLeads, useRecommendation } from "@/api/hooks";
import type { Lead } from "@/api/types";
import { Badge } from "@/components/common/Badge";
import { SectionCard } from "@/components/common/SectionCard";
import { Table } from "@/components/common/Table";
import { formatCompactCurrency, formatDateTime, titleize } from "@/lib/format";
import { useUIStore } from "@/store/ui";

const statusTone: Record<string, "slate" | "green" | "amber" | "rose" | "blue" | "violet"> = {
  new: "slate",
  engaged: "blue",
  qualified: "violet",
  opportunity: "green",
  proposal: "amber",
  won: "green",
  lost: "rose",
  dormant: "slate"
};

export function LeadsPage() {
  const leadSearch = useUIStore((state) => state.leadSearch);
  const setLeadSearch = useUIStore((state) => state.setLeadSearch);
  const selectedLeadId = useUIStore((state) => state.selectedLeadId);
  const setSelectedLeadId = useUIStore((state) => state.setSelectedLeadId);

  const leadsQuery = useLeads(leadSearch);
  const detailQuery = useLeadDetail(selectedLeadId);
  const recommendationQuery = useRecommendation(selectedLeadId);

  return (
    <div className="page-grid">
      <SectionCard
        title="Lead table"
        subtitle="Search, sort mentally, and drill into scoring explanations and timeline context."
      >
        <div className="mb-4 flex items-center gap-3 rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3">
          <Search className="h-4 w-4 text-slate-400" />
          <input
            value={leadSearch}
            onChange={(event) => setLeadSearch(event.target.value)}
            className="w-full bg-transparent text-sm outline-none placeholder:text-slate-400"
            placeholder="Search by lead, company, or email…"
          />
        </div>

        <Table<Lead>
          rows={leadsQuery.data ?? []}
          onRowClick={(lead) => setSelectedLeadId(lead.id)}
          columns={[
            {
              key: "lead",
              header: "Lead",
              cell: (lead) => (
                <div>
                  <p className="font-semibold text-slate-900">{lead.full_name}</p>
                  <p className="text-sm text-slate-500">{lead.company_name ?? lead.email ?? "Unknown company"}</p>
                </div>
              )
            },
            {
              key: "status",
              header: "Status",
              cell: (lead) => <Badge tone={statusTone[lead.status] ?? "slate"}>{lead.status}</Badge>
            },
            {
              key: "score",
              header: "Score",
              cell: (lead) => (
                <div>
                  <p className="font-semibold">{lead.score}</p>
                  <p className="text-xs text-slate-500">{lead.source.replaceAll("_", " ")}</p>
                </div>
              )
            },
            {
              key: "value",
              header: "Potential",
              cell: (lead) => formatCompactCurrency(lead.expected_value)
            },
            {
              key: "owner",
              header: "Owner",
              cell: (lead) => lead.owner ?? "Unassigned"
            }
          ]}
        />
      </SectionCard>

      <div className="space-y-6">
        <SectionCard title="Lead detail" subtitle="Scoring rationale, behavior, and conversation timeline.">
          {!detailQuery.data ? (
            <p className="text-sm text-slate-500">Select a lead from the table to inspect its lifecycle context.</p>
          ) : (
            <div className="space-y-5">
              <div>
                <div className="flex items-center gap-3">
                  <h3 className="text-xl font-semibold text-slate-950">{detailQuery.data.lead.full_name}</h3>
                  <Badge tone={statusTone[detailQuery.data.lead.status] ?? "slate"}>
                    {detailQuery.data.lead.status}
                  </Badge>
                </div>
                <p className="mt-2 text-sm text-slate-500">
                  {detailQuery.data.lead.company_name ?? detailQuery.data.lead.email}
                </p>
              </div>

              <div className="grid gap-3 sm:grid-cols-2">
                <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
                  <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Score</p>
                  <p className="mt-2 text-3xl font-semibold text-slate-950">{detailQuery.data.lead.score}</p>
                  <p className="mt-3 text-sm text-slate-500">{detailQuery.data.lead.recommended_next_step ?? "—"}</p>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
                  <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Behavior summary</p>
                  <dl className="mt-3 space-y-2 text-sm">
                    <div className="flex justify-between gap-3">
                      <dt className="text-slate-500">Dominant channel</dt>
                      <dd className="font-medium">{String(detailQuery.data.lead.behavior_summary.dominant_channel ?? "—")}</dd>
                    </div>
                    <div className="flex justify-between gap-3">
                      <dt className="text-slate-500">Urgency</dt>
                      <dd className="font-medium">{String(detailQuery.data.lead.behavior_summary.urgency ?? "—")}</dd>
                    </div>
                    <div className="flex justify-between gap-3">
                      <dt className="text-slate-500">Likelihood</dt>
                      <dd className="font-medium">
                        {String(detailQuery.data.lead.behavior_summary.likelihood_to_convert ?? "—")}
                      </dd>
                    </div>
                  </dl>
                </div>
              </div>

              <div>
                <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Scoring rationale</p>
                <ul className="mt-3 space-y-2 text-sm text-slate-600">
                  {(detailQuery.data.lead.score_reasoning.reasons ?? []).map((reason) => (
                    <li key={reason} className="rounded-xl border border-slate-200 bg-white px-3 py-2">
                      {reason}
                    </li>
                  ))}
                </ul>
              </div>

              <div>
                <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Recent interactions</p>
                <div className="mt-3 space-y-3">
                  {detailQuery.data.interactions.map((interaction) => (
                    <div key={interaction.id} className="rounded-2xl border border-slate-200 p-4">
                      <div className="flex items-center justify-between gap-4">
                        <div>
                          <p className="font-medium text-slate-900">
                            {titleize(interaction.kind)} · {interaction.channel}
                          </p>
                          <p className="mt-1 text-sm text-slate-500">{interaction.subject ?? interaction.content}</p>
                        </div>
                        <p className="text-xs text-slate-400">{formatDateTime(interaction.occurred_at)}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </SectionCard>

        <SectionCard title="Recommended message" subtitle="Current outreach recommendation from the smart layer.">
          {!recommendationQuery.data ? (
            <p className="text-sm text-slate-500">Select a lead to generate the current recommendation.</p>
          ) : (
            <div className="space-y-3">
              <div className="flex items-center gap-2">
                <Badge tone="blue">{recommendationQuery.data.channel}</Badge>
                <Badge tone="violet">{Math.round(recommendationQuery.data.confidence * 100)}% confidence</Badge>
              </div>
              <div>
                <p className="text-sm font-semibold text-slate-900">{recommendationQuery.data.subject}</p>
                <p className="mt-2 whitespace-pre-line text-sm text-slate-600">{recommendationQuery.data.body}</p>
              </div>
              <p className="text-sm text-slate-500">{recommendationQuery.data.rationale}</p>
            </div>
          )}
        </SectionCard>
      </div>
    </div>
  );
}
