import { useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Register() {
  const { handleRegister } = useAuth();
  const [form, setForm]    = useState({ username: "", email: "", password: "" });
  const [error, setError]  = useState("");
  const [loading, setLoading] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await handleRegister(form.username, form.email, form.password);
    } catch (err) {
      setError(err.response?.data?.error || "Registration failed");
    } finally {
      setLoading(false);
    }
  };

  const set = (field) => (e) => setForm(f => ({ ...f, [field]: e.target.value }));

  return (
    <div style={styles.page}>
      <div style={styles.card}>
        <h1 style={styles.title}>🏸 Badminton Club</h1>
        <p style={styles.sub}>Create your account</p>
        {error && <div style={styles.error}>{error}</div>}
        <form onSubmit={submit} style={styles.form}>
          <input style={styles.input} placeholder="Username" minLength={3}
            value={form.username} onChange={set("username")} required />
          <input style={styles.input} type="email" placeholder="Email"
            value={form.email}    onChange={set("email")}    required />
          <input style={styles.input} type="password" placeholder="Password (min 8 chars)" minLength={8}
            value={form.password} onChange={set("password")} required />
          <button style={styles.btn} disabled={loading}>
            {loading ? "Creating account..." : "Create account"}
          </button>
        </form>
        <p style={styles.footer}>
          Have an account? <Link to="/login" style={styles.link}>Sign in</Link>
        </p>
      </div>
    </div>
  );
}

const styles = {
  page:  { minHeight: "100vh", display: "flex", alignItems: "center",
            justifyContent: "center", background: "#f8fafc" },
  card:  { background: "#fff", borderRadius: 16, padding: "40px 36px",
            boxShadow: "0 4px 24px rgba(0,0,0,0.08)", width: "100%", maxWidth: 400 },
  title: { fontSize: 24, fontWeight: 700, color: "#1e293b", margin: "0 0 4px" },
  sub:   { color: "#64748b", fontSize: 14, marginBottom: 24 },
  error: { background: "#fee2e2", color: "#dc2626", padding: "10px 14px",
            borderRadius: 8, fontSize: 14, marginBottom: 16 },
  form:  { display: "flex", flexDirection: "column", gap: 12 },
  input: { padding: "10px 14px", borderRadius: 8, border: "1px solid #e2e8f0",
            fontSize: 14, outline: "none" },
  btn:   { padding: "11px", borderRadius: 8, background: "#6366f1", color: "#fff",
            border: "none", fontWeight: 600, fontSize: 15, cursor: "pointer", marginTop: 4 },
  footer:{ textAlign: "center", marginTop: 20, fontSize: 14, color: "#64748b" },
  link:  { color: "#6366f1", fontWeight: 600, textDecoration: "none" },
};