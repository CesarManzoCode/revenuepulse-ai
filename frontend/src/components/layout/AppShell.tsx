import { PropsWithChildren } from "react";
import { useLocation } from "react-router-dom";

import { Sidebar } from "./Sidebar";
import { TopBar } from "./TopBar";

const titles: Record<string, { title: string; subtitle: string }> = {
  "/": {
    title: "Revenue command center",
    subtitle: "Monitor pipeline health, attribution, automation, and conversion signals in one place."
  },
  "/leads": {
    title: "Lead management",
    subtitle: "Inspect scoring rationale, behavioral signals, and recommended next actions."
  },
  "/pipeline": {
    title: "Pipeline view",
    subtitle: "See active opportunities by stage with score-informed prioritization."
  },
  "/campaigns": {
    title: "Campaign performance",
    subtitle: "Track spend efficiency, influenced pipeline, and closed-won revenue by campaign."
  },
  "/alerts": {
    title: "Alerts & automation",
    subtitle: "Review escalations, automation outcomes, and operational follow-up load."
  }
};

export function AppShell({ children }: PropsWithChildren) {
  const location = useLocation();
  const meta = titles[location.pathname] ?? titles["/"];

  return (
    <div className="min-h-screen bg-slate-50 lg:flex">
      <Sidebar />
      <main className="flex-1">
        <div className="mx-auto max-w-7xl px-4 py-6 sm:px-6 lg:px-10">
          <TopBar title={meta.title} subtitle={meta.subtitle} />
          {children}
        </div>
      </main>
    </div>
  );
}
