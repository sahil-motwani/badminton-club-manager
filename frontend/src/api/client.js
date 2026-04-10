import axios from "axios";

const api = axios.create({
  baseURL: "http://localhost:5000/api",
});

// Attach JWT token to every request automatically
api.interceptors.request.use((config) => {
  const token = sessionStorage.getItem("token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// If any response returns 401, clear session and redirect to login
api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      sessionStorage.removeItem("token");
      sessionStorage.removeItem("user");
      window.location.href = "/login";
    }
    return Promise.reject(err);
  }
);

// ── Auth ──────────────────────────────────────────────────────────────────────
export const register = (data) => api.post("/auth/register", data);
export const login    = (data) => api.post("/auth/login", data);

// ── Players ───────────────────────────────────────────────────────────────────
export const getPlayers      = ()   => api.get("/players/");
export const getPlayer       = (id) => api.get(`/players/${id}`);
export const getPlayerStats  = (id) => api.get(`/players/${id}/stats`);

// ── Matches ───────────────────────────────────────────────────────────────────
export const getMatches  = ()     => api.get("/matches/");
export const logMatch    = (data) => api.post("/matches/", data);