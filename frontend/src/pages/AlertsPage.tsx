import { Loader2, Play } from "lucide-react";

import { useAlerts, useAutomationEvents, useRunAutomation } from "@/api/hooks";
import { Badge } from "@/components/common/Badge";
import { SectionCard } from "@/components/common/SectionCard";
import { Table } from "@/components/common/Table";
import { formatDateTime } from "@/lib/format";

export function AlertsPage() {
  const alertsQuery = useAlerts();
  const eventsQuery = useAutomationEvents();
  const runAutomation = useRunAutomation();

  return (
    <div className="space-y-6">
      <SectionCard
        title="Automation control"
        subtitle="Manually trigger a synchronous automation sweep for demo and QA workflows."
        action={
          <button
            type="button"
            onClick={() => runAutomation.mutate()}
            className="inline-flex items-center gap-2 rounded-xl bg-slate-950 px-4 py-2 text-sm font-medium text-white transition hover:bg-slate-800"
          >
            {runAutomation.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}
            Run automation sweep
          </button>
        }
      >
        {runAutomation.data ? (
          <div className="grid gap-4 md:grid-cols-4">
            <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
              <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Triggered</p>
              <p className="mt-2 text-2xl font-semibold text-slate-950">{runAutomation.data.triggered_events}</p>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
              <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Messages sent</p>
              <p className="mt-2 text-2xl font-semibold text-slate-950">{runAutomation.data.executed_messages}</p>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
              <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Alerts created</p>
              <p className="mt-2 text-2xl font-semibold text-slate-950">{runAutomation.data.created_alerts}</p>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
              <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Skipped</p>
              <p className="mt-2 text-2xl font-semibold text-slate-950">{runAutomation.data.skipped_events}</p>
            </div>
          </div>
        ) : (
          <p className="text-sm text-slate-500">
            Run a sweep to evaluate hot leads, stale opportunities, and human-review risk signals.
          </p>
        )}
      </SectionCard>

      <div className="page-grid">
        <SectionCard
          title="Human review alerts"
          subtitle="Escalations created by the rule engine when risk signals require manual intervention."
        >
          <div className="space-y-3">
            {(alertsQuery.data ?? []).map((alert) => (
              <div key={alert.id} className="rounded-2xl border border-amber-200 bg-amber-50 p-4">
                <div className="flex items-center justify-between gap-4">
                  <div>
                    <p className="font-semibold text-amber-900">{alert.rule_name}</p>
                    <p className="mt-1 text-sm text-amber-800">{alert.description}</p>
                  </div>
                  <Badge tone="amber">{alert.status}</Badge>
                </div>
                <p className="mt-3 text-sm text-amber-900">
                  Lead: {String(alert.payload.lead_name ?? "Unknown")} · Contact: {String(alert.payload.contact ?? "—")}
                </p>
              </div>
            ))}
          </div>
        </SectionCard>

        <SectionCard title="Recent automation events" subtitle="Audit trail of message sends, alerts, and no-op evaluations.">
          <Table
            rows={eventsQuery.data ?? []}
            columns={[
              { key: "rule", header: "Rule", cell: (row) => row.rule_name },
              {
                key: "status",
                header: "Status",
                cell: (row) => <Badge tone={row.status === "executed" ? "green" : row.status === "pending" ? "amber" : "slate"}>{row.status}</Badge>
              },
              { key: "action", header: "Action", cell: (row) => row.action },
              { key: "at", header: "Created", cell: (row) => formatDateTime(row.created_at) }
            ]}
          />
        </SectionCard>
      </div>
    </div>
  );
}
