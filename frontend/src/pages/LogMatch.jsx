import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getPlayers, logMatch } from "../api/client";

export default function LogMatch() {
  const navigate = useNavigate();
  const [players, setPlayers] = useState([]);
  const [form, setForm]       = useState({ player1_id: "", player2_id: "", score: "", notes: "" });
  const [error, setError]     = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => { getPlayers().then(r => setPlayers(r.data)); }, []);

  const set = (field) => (e) => setForm(f => ({ ...f, [field]: e.target.value }));

  const submit = async (e) => {
    e.preventDefault();
    setError("");

    if (form.player1_id === form.player2_id) {
      setError("Player 1 and Player 2 must be different.");
      return;
    }

    setLoading(true);
    try {
      await logMatch({
        player1_id: Number(form.player1_id),
        player2_id: Number(form.player2_id),
        score: form.score.trim(),
        notes: form.notes,
      });
      navigate("/");
    } catch (err) {
      setError(err.response?.data?.detail || err.response?.data?.error || "Failed to log match");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={styles.page}>
      <h2 style={styles.heading}>Log a match</h2>

      <div style={styles.card}>
        {error && <div style={styles.error}>{error}</div>}

        <form onSubmit={submit} style={styles.form}>
          <div style={styles.row}>
            <div style={styles.field}>
              <label style={styles.label}>Player 1</label>
              <select style={styles.select} value={form.player1_id} onChange={set("player1_id")} required>
                <option value="">Select player</option>
                {players.map(p => <option key={p.id} value={p.id}>{p.username}</option>)}
              </select>
            </div>
            <div style={styles.vs}>vs</div>
            <div style={styles.field}>
              <label style={styles.label}>Player 2</label>
              <select style={styles.select} value={form.player2_id} onChange={set("player2_id")} required>
                <option value="">Select player</option>
                {players.map(p => <option key={p.id} value={p.id}>{p.username}</option>)}
              </select>
            </div>
          </div>

          <div style={styles.field}>
            <label style={styles.label}>Score</label>
            <input style={styles.input} placeholder="e.g. 21-18,21-15 or 21-18,15-21,21-19"
              value={form.score} onChange={set("score")} required />
            <p style={styles.hint}>
              Format: <code>P1score-P2score</code> per game, comma-separated.<br />
              Rules: first to 21 (lead by 2), deuce at 20-20, hard cap at 30. Winner must win 2 games.
            </p>
          </div>

          <div style={styles.field}>
            <label style={styles.label}>Notes <span style={styles.optional}>(optional)</span></label>
            <input style={styles.input} placeholder="e.g. Club night, friendly match"
              value={form.notes} onChange={set("notes")} />
          </div>

          <button style={styles.btn} disabled={loading}>
            {loading ? "Saving..." : "Save match"}
          </button>
        </form>
      </div>
    </div>
  );
}

const styles = {
  page:     { maxWidth: 600, margin: "0 auto" },
  heading:  { fontSize: 24, fontWeight: 700, color: "#1e293b", marginBottom: 24 },
  card:     { background: "#fff", borderRadius: 16, padding: "32px",
               boxShadow: "0 1px 4px rgba(0,0,0,0.07)" },
  error:    { background: "#fee2e2", color: "#dc2626", padding: "10px 14px",
               borderRadius: 8, fontSize: 14, marginBottom: 20 },
  form:     { display: "flex", flexDirection: "column", gap: 20 },
  row:      { display: "flex", alignItems: "flex-end", gap: 12 },
  field:    { display: "flex", flexDirection: "column", gap: 6, flex: 1 },
  label:    { fontSize: 13, fontWeight: 600, color: "#475569" },
  optional: { fontWeight: 400, color: "#94a3b8" },
  select:   { padding: "10px 13px", borderRadius: 8, border: "1px solid #e2e8f0",
               fontSize: 14, background: "#fff" },
  input:    { padding: "10px 13px", borderRadius: 8, border: "1px solid #e2e8f0", fontSize: 14 },
  hint:     { fontSize: 12, color: "#94a3b8", margin: "4px 0 0", lineHeight: 1.6 },
  vs:       { fontSize: 16, fontWeight: 700, color: "#94a3b8", paddingBottom: 10 },
  btn:      { padding: "12px", borderRadius: 8, background: "#6366f1", color: "#fff",
               border: "none", fontWeight: 600, fontSize: 15, cursor: "pointer" },
};