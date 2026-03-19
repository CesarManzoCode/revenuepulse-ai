import { usePipeline } from "@/api/hooks";
import { Badge } from "@/components/common/Badge";
import { SectionCard } from "@/components/common/SectionCard";
import { formatCompactCurrency } from "@/lib/format";

const orderedStages = ["new", "engaged", "qualified", "opportunity", "proposal", "won", "dormant"];

export function PipelinePage() {
  const pipelineQuery = usePipeline();

  if (pipelineQuery.isLoading) {
    return <div className="text-sm text-slate-500">Loading pipeline stages…</div>;
  }

  const stages = pipelineQuery.data?.stages ?? {};

  return (
    <SectionCard
      title="Pipeline board"
      subtitle="Sales-ready prioritization by status, score, and projected value."
    >
      <div className="grid gap-4 xl:grid-cols-6">
        {orderedStages.map((stage) => (
          <div key={stage} className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
            <div className="mb-4 flex items-center justify-between">
              <p className="text-sm font-semibold capitalize text-slate-900">{stage}</p>
              <Badge tone="slate">{(stages[stage] ?? []).length}</Badge>
            </div>
            <div className="space-y-3">
              {(stages[stage] ?? []).map((lead) => (
                <div key={lead.id} className="rounded-2xl border border-slate-200 bg-white p-3">
                  <p className="font-medium text-slate-900">{lead.full_name}</p>
                  <p className="mt-1 text-sm text-slate-500">{lead.company_name ?? "Unknown company"}</p>
                  <div className="mt-3 flex items-center justify-between text-xs text-slate-500">
                    <span>Score {lead.score}</span>
                    <span>{formatCompactCurrency(lead.expected_value)}</span>
                  </div>
                  {lead.recommended_next_step ? (
                    <p className="mt-3 text-xs text-slate-600">{lead.recommended_next_step}</p>
                  ) : null}
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </SectionCard>
  );
}
