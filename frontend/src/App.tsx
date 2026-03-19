import { Route, Routes } from "react-router-dom";

import { AppShell } from "@/components/layout/AppShell";
import { AlertsPage } from "@/pages/AlertsPage";
import { CampaignsPage } from "@/pages/CampaignsPage";
import { DashboardPage } from "@/pages/DashboardPage";
import { LeadsPage } from "@/pages/LeadsPage";
import { PipelinePage } from "@/pages/PipelinePage";

export default function App() {
  return (
    <AppShell>
      <Routes>
        <Route path="/" element={<DashboardPage />} />
        <Route path="/leads" element={<LeadsPage />} />
        <Route path="/pipeline" element={<PipelinePage />} />
        <Route path="/campaigns" element={<CampaignsPage />} />
        <Route path="/alerts" element={<AlertsPage />} />
      </Routes>
    </AppShell>
  );
}
