import { Clock3 } from "lucide-react";

type TopBarProps = {
  title: string;
  subtitle: string;
};

export function TopBar({ title, subtitle }: TopBarProps) {
  const currentDate = new Intl.DateTimeFormat("en-US", {
    dateStyle: "full",
    timeStyle: "short"
  }).format(new Date());

  return (
    <div className="mb-6 flex flex-col justify-between gap-4 border-b border-slate-200 pb-5 md:flex-row md:items-center">
      <div>
        <h1 className="text-2xl font-semibold text-slate-950">{title}</h1>
        <p className="mt-1 text-sm text-slate-500">{subtitle}</p>
      </div>
      <div className="inline-flex items-center gap-2 rounded-full border border-slate-200 bg-white px-4 py-2 text-sm text-slate-600">
        <Clock3 className="h-4 w-4" />
        {currentDate}
      </div>
    </div>
  );
}
