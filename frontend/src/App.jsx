import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext";
import ProtectedRoute from "./components/ProtectedRoute";
import Navbar        from "./components/Navbar";
import Login         from "./pages/Login";
import Register      from "./pages/Register";
import PlayersList   from "./pages/PlayersList";
import PlayerProfile from "./pages/PlayerProfile";
import LogMatch      from "./pages/LogMatch";

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          {/* Public */}
          <Route path="/login"    element={<Login />} />
          <Route path="/register" element={<Register />} />

          {/* Protected */}
          <Route element={<ProtectedRoute />}>
            <Route element={<Navbar />}>
              <Route path="/"                    element={<PlayersList />} />
              <Route path="/players/:id"         element={<PlayerProfile />} />
              <Route path="/matches/log"         element={<LogMatch />} />
            </Route>
          </Route>

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}