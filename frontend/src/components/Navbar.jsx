import { Link, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Navbar() {
  const { user, handleLogout } = useAuth();
  const navigate = useNavigate();

  return (
    <div style={{ minHeight: "100vh", background: "#f8fafc" }}>
      <nav style={styles.nav}>
        <Link to="/" style={styles.brand}>🏸 Badminton Club</Link>
        <div style={styles.links}>
          <Link to="/"           style={styles.link}>Players</Link>
          <Link to="/matches/log" style={styles.link}>Log Match</Link>
        </div>
        <div style={styles.user}>
          <span style={styles.username}>{user?.username}</span>
          <button onClick={handleLogout} style={styles.logoutBtn}>Logout</button>
        </div>
      </nav>
      <main style={styles.main}>
        <Outlet />
      </main>
    </div>
  );
}

const styles = {
  nav: {
    display: "flex", alignItems: "center", justifyContent: "space-between",
    padding: "0 32px", height: 60, background: "#fff",
    borderBottom: "1px solid #e2e8f0", position: "sticky", top: 0, zIndex: 10,
  },
  brand:     { fontWeight: 700, fontSize: 18, color: "#1e293b", textDecoration: "none" },
  links:     { display: "flex", gap: 24 },
  link:      { color: "#475569", textDecoration: "none", fontSize: 14, fontWeight: 500 },
  user:      { display: "flex", alignItems: "center", gap: 12 },
  username:  { fontSize: 14, color: "#64748b" },
  logoutBtn: {
    fontSize: 13, padding: "6px 14px", borderRadius: 6,
    border: "1px solid #e2e8f0", background: "#fff",
    color: "#475569", cursor: "pointer",
  },
  main: { maxWidth: 1100, margin: "0 auto", padding: "32px 24px" },
};