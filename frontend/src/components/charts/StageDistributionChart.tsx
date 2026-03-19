import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";

const palette = ["#0f172a", "#0284c7", "#7c3aed", "#10b981", "#f59e0b", "#ef4444", "#94a3b8", "#14b8a6"];

type StageDistributionChartProps = {
  distribution: Record<string, number>;
};

export function StageDistributionChart({ distribution }: StageDistributionChartProps) {
  const data = Object.entries(distribution).map(([name, value]) => ({ name, value }));

  return (
    <div className="h-80 w-full">
      <ResponsiveContainer>
        <PieChart>
          <Pie data={data} dataKey="value" nameKey="name" outerRadius={100} innerRadius={65}>
            {data.map((entry, index) => (
              <Cell key={entry.name} fill={palette[index % palette.length]} />
            ))}
          </Pie>
          <Tooltip />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}
