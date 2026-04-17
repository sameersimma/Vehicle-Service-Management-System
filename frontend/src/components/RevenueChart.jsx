import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

function RevenueChart({ title, data, color }) {
  return (
    <section className="panel chart-panel">
      <div className="panel-heading">
        <h3>{title}</h3>
        <span>{data.length ? `${data.length} points` : "No payments yet"}</span>
      </div>
      <div className="chart-wrap">
        <ResponsiveContainer width="100%" height={260}>
          <BarChart data={data} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e8dccf" />
            <XAxis dataKey="label" tick={{ fill: "#6f5d50", fontSize: 12 }} />
            <YAxis tick={{ fill: "#6f5d50", fontSize: 12 }} />
            <Tooltip formatter={(value) => [`Rs. ${value}`, "Revenue"]} />
            <Bar dataKey="revenue" fill={color} radius={[8, 8, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </section>
  );
}

export default RevenueChart;
