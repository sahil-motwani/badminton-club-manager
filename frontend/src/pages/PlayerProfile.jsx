import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import {
  PieChart, Pie, Cell, Tooltip, ResponsiveContainer,
  LineChart, Line, XAxis, YAxis, CartesianGrid,
  BarChart, Bar, Legend,
} from "recharts";
import { getPlayerStats } from "../api/client";
import StatCard  from "../components/StatCard";
import MatchTable from "../components/MatchTable";

export default function PlayerProfile() {
  const { id } = useParams();
  const [data, setData]     = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getPlayerStats(id)
      .then(r => setData(r.data))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) return <p style={{ color: "#94a3b8" }}>Loading...</p>;
  if (!data)   return <p style={{ color: "#dc2626" }}>Player not found.</p>;

  const history = data.match_history || [];

  // Pie chart: wins vs losses
  const pieData = [
    { name: "Wins",   value: data.wins },
    { name: "Losses", value: data.losses },
  ];

  // Line chart: cumulative win rate over time (oldest → newest)
  const trendData = [...history].reverse().map((m, i) => {
    const slice = [...history].reverse().slice(0, i + 1);
    const wins  = slice.filter(x => x.result === "win").length;
    return {
      match: `#${i + 1}`,
      winRate: Math.round((wins / (i + 1)) * 100),
    };
  });

  // Bar chart: points scored per match (first game only for simplicity)
  const barData = [...history].reverse().map((m, i) => {
    const firstGame = m.score.split(",")[0] || "";
    const [myScore] = firstGame.split("-").map(Number);
    return { match: `#${i + 1}`, points: isNaN(myScore) ? 0 : myScore };
  });

  return (
    <div>
      {/* Back */}
      <Link to="/" style={styles.back}>← All players</Link>

      {/* Header */}
      <div style={styles.header}>
        <div style={styles.avatar}>{data.username[0].toUpperCase()}</div>
        <div>
          <h2 style={styles.name}>{data.username}</h2>
          <p style={styles.email}>{data.email}</p>
          <p style={styles.joined}>Joined {new Date(data.joined_at).toLocaleDateString()}</p>
        </div>
      </div>

      {/* Stat cards */}
      <div style={styles.cards}>
        <StatCard label="Total matches" value={data.total_matches} accent="#6366f1" />
        <StatCard label="Wins"          value={data.wins}          accent="#22c55e" />
        <StatCard label="Losses"        value={data.losses}        accent="#ef4444" />
        <StatCard label="Win rate"      value={`${data.win_rate}%`} accent="#f59e0b" />
      </div>

      {data.total_matches === 0 ? (
        <div style={styles.empty}>No matches played yet.</div>
      ) : (
        <>
          {/* Charts row */}
          <div style={styles.chartsRow}>
            {/* Pie */}
            <div style={styles.chartCard}>
              <h3 style={styles.chartTitle}>Win / Loss ratio</h3>
              <ResponsiveContainer width="100%" height={220}>
                <PieChart>
                  <Pie data={pieData} cx="50%" cy="50%" innerRadius={55} outerRadius={85}
                    paddingAngle={4} dataKey="value" label={({ name, percent }) =>
                      `${name} ${(percent * 100).toFixed(0)}%`}>
                    <Cell fill="#22c55e" />
                    <Cell fill="#ef4444" />
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>

            {/* Win rate trend */}
            <div style={styles.chartCard}>
              <h3 style={styles.chartTitle}>Win rate over time</h3>
              <ResponsiveContainer width="100%" height={220}>
                <LineChart data={trendData} margin={{ top: 5, right: 16, left: 0, bottom: 5 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                  <XAxis dataKey="match" tick={{ fontSize: 12 }} />
                  <YAxis unit="%" domain={[0, 100]} tick={{ fontSize: 12 }} />
                  <Tooltip formatter={v => `${v}%`} />
                  <Line type="monotone" dataKey="winRate" stroke="#6366f1" strokeWidth={2} dot={false} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Bar chart */}
          <div style={{ ...styles.chartCard, marginBottom: 32 }}>
            <h3 style={styles.chartTitle}>Points scored per match (game 1)</h3>
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={barData} margin={{ top: 5, right: 16, left: 0, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                <XAxis dataKey="match" tick={{ fontSize: 12 }} />
                <YAxis domain={[0, 30]} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="points" fill="#6366f1" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* Match history */}
          <div style={styles.chartCard}>
            <h3 style={styles.chartTitle}>Match history</h3>
            <MatchTable matches={history} />
          </div>
        </>
      )}
    </div>
  );
}

const styles = {
  back:      { fontSize: 14, color: "#6366f1", textDecoration: "none", fontWeight: 500 },
  header:    { display: "flex", alignItems: "center", gap: 20, margin: "24px 0 28px" },
  avatar:    { width: 64, height: 64, borderRadius: "50%", background: "#e0e7ff",
                color: "#6366f1", display: "flex", alignItems: "center", justifyContent: "center",
                fontWeight: 700, fontSize: 28, flexShrink: 0 },
  name:      { fontSize: 24, fontWeight: 700, color: "#1e293b", margin: 0 },
  email:     { fontSize: 14, color: "#64748b", margin: "4px 0 2px" },
  joined:    { fontSize: 13, color: "#94a3b8", margin: 0 },
  cards:     { display: "flex", gap: 16, flexWrap: "wrap", marginBottom: 32 },
  chartsRow: { display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16, marginBottom: 16 },
  chartCard: { background: "#fff", borderRadius: 12, padding: "20px 24px",
                boxShadow: "0 1px 4px rgba(0,0,0,0.07)" },
  chartTitle:{ fontSize: 15, fontWeight: 600, color: "#1e293b", marginBottom: 16 },
  empty:     { color: "#94a3b8", fontSize: 15, marginTop: 32 },
};