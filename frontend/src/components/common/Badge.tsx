import clsx from "clsx";

type BadgeProps = {
  children: React.ReactNode;
  tone?: "slate" | "green" | "amber" | "rose" | "blue" | "violet";
};

const styles = {
  slate: "bg-slate-100 text-slate-700 border-slate-200",
  green: "bg-emerald-50 text-emerald-700 border-emerald-200",
  amber: "bg-amber-50 text-amber-700 border-amber-200",
  rose: "bg-rose-50 text-rose-700 border-rose-200",
  blue: "bg-sky-50 text-sky-700 border-sky-200",
  violet: "bg-violet-50 text-violet-700 border-violet-200"
};

export function Badge({ children, tone = "slate" }: BadgeProps) {
  return (
    <span
      className={clsx(
        "inline-flex items-center rounded-full border px-2.5 py-1 text-xs font-medium uppercase tracking-wide",
        styles[tone]
      )}
    >
      {children}
    </span>
  );
}
