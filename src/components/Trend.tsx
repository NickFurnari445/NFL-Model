import {
  AreaChart,
  Area,
  CartesianGrid,
  Tooltip,
  XAxis,
  YAxis,
  ResponsiveContainer,
} from "recharts";
import { history } from "../outputs/demo";
import { useState } from "react";
import { signed } from "../stats";
export default function Trend({ week }: { week: number }) {
  const [range, set] = useState(0);
  const values = history.slice(0, week).slice(-range);
  return (
    <section>
      <div className="flex justify-between items-center">
        <h2>Model performance</h2>
        <select
          aria-label="Chart period"
          value={range}
          onChange={(e) => set(+e.target.value)}
        >
          <option value={0}>Season</option>
          <option value={6}>Last 6 weeks</option>
        </select>
      </div>
      <p className="mt-3">Weekly pick accuracy · League</p>
      <strong className="text-3xl">{values.at(-1)}%</strong>
      <span
        className={
          values.at(-1)! < values.at(-2)!
            ? "text-rose-300 ml-3"
            : "text-emerald-300 ml-3"
        }
      >
        {signed(values.at(-1)! - values.at(-2)!)} pp
      </span>
      <div style={{ height: 156, marginTop: 16 }}>
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart
            margin={{ right: 15, top: 6 }}
            data={values.map((accuracy, i) => ({
              accuracy,
              week: "W" + (week - values.length + i + 1),
            }))}
          >
            <defs>
              <linearGradient id="fill" x1="0" y1="0" x2="0" y2="1">
                <stop stopColor="#38dfbf" stopOpacity=".34" />
                <stop offset="100%" stopColor="#38dfbf" stopOpacity="0" />
              </linearGradient>
            </defs>
            <CartesianGrid
              stroke="#293647"
              vertical={false}
              strokeDasharray="4 4"
            />
            <XAxis dataKey="week" axisLine={false} tickLine={false} />
            <YAxis
              domain={[40, 80]}
              width={38}
              unit="%"
              axisLine={false}
              tickLine={false}
            />
            <Tooltip
              contentStyle={{ background: "#111c2b", border: "none" }}
              formatter={(v) => v + "%"}
            />
            <Area
              dataKey="accuracy"
              stroke="#38dfbf"
              strokeWidth={2.5}
              fill="url(#fill)"
              dot={{ r: 3, fill: "#38dfbf" }}
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </section>
  );
}
