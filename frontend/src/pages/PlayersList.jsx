import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getPlayers } from "../api/client";

export default function PlayersList() {
  const [players, setPlayers] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getPlayers()
      .then(r => setPlayers(r.data))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div>
      <div style={styles.headerRow}>
        <h2 style={styles.heading}>Players</h2>
        <p style={styles.sub}>All registered club members</p>
      </div>

      {loading ? (
        <p style={{ color: "#94a3b8" }}>Loading...</p>
      ) : players.length === 0 ? (
        <p style={{ color: "#94a3b8" }}>No players yet. Members will appear here once they register.</p>
      ) : (
        <div style={styles.grid}>
          {players.map(p => (
            <Link key={p.id} to={`/players/${p.id}`} style={styles.card}>
              <div style={styles.avatar}>{p.username[0].toUpperCase()}</div>
              <div>
                <div style={styles.name}>{p.username}</div>
                <div style={styles.email}>{p.email}</div>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}

const styles = {
  headerRow: { marginBottom: 28 },
  heading:   { fontSize: 24, fontWeight: 700, color: "#1e293b", margin: "0 0 4px" },
  sub:       { fontSize: 14, color: "#94a3b8", margin: 0 },
  grid:      { display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(240px, 1fr))", gap: 16 },
  card:      { display: "flex", alignItems: "center", gap: 14, background: "#fff",
                borderRadius: 12, padding: "16px 20px", boxShadow: "0 1px 4px rgba(0,0,0,0.07)",
                textDecoration: "none", transition: "box-shadow 0.15s" },
  avatar:    { width: 44, height: 44, borderRadius: "50%", background: "#e0e7ff",
                color: "#6366f1", display: "flex", alignItems: "center", justifyContent: "center",
                fontWeight: 700, fontSize: 18, flexShrink: 0 },
  name:      { fontWeight: 600, color: "#1e293b", fontSize: 15 },
  email:     { fontSize: 13, color: "#94a3b8", marginTop: 2 },
};