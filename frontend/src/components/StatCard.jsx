export default function StatCard({ label, value, accent = "#6366f1" }) {
  return (
    <div style={{ ...styles.card, borderTop: `4px solid ${accent}` }}>
      <div style={styles.value}>{value}</div>
      <div style={styles.label}>{label}</div>
    </div>
  );
}

const styles = {
  card:  {
    background: "#fff", borderRadius: 12, padding: "24px 20px",
    boxShadow: "0 1px 4px rgba(0,0,0,0.07)", minWidth: 130, flex: 1,
  },
  value: { fontSize: 32, fontWeight: 700, color: "#1e293b", lineHeight: 1 },
  label: { fontSize: 13, color: "#64748b", marginTop: 6, fontWeight: 500 },
};