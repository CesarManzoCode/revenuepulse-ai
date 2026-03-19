import { BarChart3, Bell, Bot, GitBranch, LayoutDashboard, Users } from "lucide-react";
import clsx from "clsx";
import { NavLink } from "react-router-dom";

const navigation = [
  { to: "/", label: "Overview", icon: LayoutDashboard },
  { to: "/leads", label: "Leads", icon: Users },
  { to: "/pipeline", label: "Pipeline", icon: GitBranch },
  { to: "/campaigns", label: "Campaigns", icon: BarChart3 },
  { to: "/alerts", label: "Alerts", icon: Bell }
];

export function Sidebar() {
  return (
    <aside className="hidden w-72 flex-col border-r border-slate-200 bg-slate-950 p-6 text-slate-100 lg:flex">
      <div className="mb-8 flex items-center gap-3">
        <div className="rounded-2xl bg-sky-500/20 p-3 text-sky-300">
          <Bot className="h-6 w-6" />
        </div>
        <div>
          <p className="text-sm font-semibold uppercase tracking-[0.18em] text-sky-300">RevenuePulse AI</p>
          <p className="text-sm text-slate-400">Intelligent sales automation</p>
        </div>
      </div>

      <nav className="space-y-2">
        {navigation.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === "/"}
              className={({ isActive }) =>
                clsx(
                  "flex items-center gap-3 rounded-2xl px-4 py-3 text-sm font-medium transition",
                  isActive
                    ? "bg-white/10 text-white"
                    : "text-slate-400 hover:bg-white/5 hover:text-white"
                )
              }
            >
              <Icon className="h-4 w-4" />
              {item.label}
            </NavLink>
          );
        })}
      </nav>

      <div className="mt-auto rounded-2xl border border-white/10 bg-white/5 p-4">
        <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">Production posture</p>
        <ul className="mt-3 space-y-2 text-sm text-slate-300">
          <li>• Clean Architecture backend</li>
          <li>• Celery-powered automation sweeps</li>
          <li>• Revenue attribution and lifecycle analytics</li>
        </ul>
      </div>
    </aside>
  );
}
