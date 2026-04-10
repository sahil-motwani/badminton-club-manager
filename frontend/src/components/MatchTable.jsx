export default function MatchTable({ matches }) {
  if (!matches?.length)
    return <p style={{ color: "#94a3b8", fontSize: 14 }}>No matches recorded yet.</p>;

  return (
    <div style={{ overflowX: "auto" }}>
      <table style={styles.table}>
        <thead>
          <tr>
            {["Opponent", "Score", "Result", "Date"].map((h) => (
              <th key={h} style={styles.th}>{h}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {matches.map((m) => (
            <tr key={m.match_id} style={styles.tr}>
              <td style={styles.td}>{m.opponent}</td>
              <td style={styles.td}><code style={styles.score}>{m.score}</code></td>
              <td style={styles.td}>
                <span style={{ ...styles.badge, ...(m.result === "win" ? styles.win : styles.loss) }}>
                  {m.result}
                </span>
              </td>
              <td style={{ ...styles.td, color: "#94a3b8" }}>
                {new Date(m.played_at).toLocaleDateString()}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

const styles = {
  table:  { width: "100%", borderCollapse: "collapse", fontSize: 14 },
  th:     { textAlign: "left", padding: "10px 16px", color: "#64748b", fontWeight: 600,
             borderBottom: "2px solid #e2e8f0", whiteSpace: "nowrap" },
  tr:     { borderBottom: "1px solid #f1f5f9" },
  td:     { padding: "12px 16px", color: "#1e293b" },
  score:  { background: "#f1f5f9", padding: "2px 8px", borderRadius: 4, fontSize: 13 },
  badge:  { padding: "3px 10px", borderRadius: 20, fontSize: 12, fontWeight: 600 },
  win:    { background: "#dcfce7", color: "#16a34a" },
  loss:   { background: "#fee2e2", color: "#dc2626" },
};