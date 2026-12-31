
import {
  Routes,
  Route,
  Navigate,
} from "react-router-dom";

import AppLayout from "../layouts/AppLayout";
import AuthLayout from "../layouts/AuthLayout";

import Login from "../pages/auth/Login";
import Register from "../pages/auth/Register";

import Dashboard from "../pages/Dashboard";
import Applications from "../pages/Applications";
import Resumes from "../pages/Resumes";
import AIMatching from "../pages/AIMatching";
import Analytics from "../pages/Analytics";
import Profile from "../pages/Profile";
import Settings from "../pages/Settings";
import NotFound from "../pages/NotFound";

function AppRoutes() {
  return (
    <Routes>

      {/* Authentication layout */}

      <Route element={<AuthLayout />}>

        <Route
          path="login"
          element={<Login />}
        />

        <Route
          path="register"
          element={<Register />}
        />

      </Route>

      {/* Main application layout */}

      <Route element={<AppLayout />}>

        <Route
          index
          element={
            <Navigate
              to="/dashboard"
              replace
            />
          }
        />

        <Route
          path="dashboard"
          element={<Dashboard />}
        />

        <Route
          path="applications"
          element={<Applications />}
        />

        <Route
          path="resumes"
          element={<Resumes />}
        />

        <Route
          path="ai-matching"
          element={<AIMatching />}
        />

        <Route
          path="analytics"
          element={<Analytics />}
        />

        <Route
          path="profile"
          element={<Profile />}
        />

        <Route
          path="settings"
          element={<Settings />}
        />

        <Route
          path="*"
          element={<NotFound />}
        />

      </Route>

    </Routes>
  );
}

export default AppRoutes;
