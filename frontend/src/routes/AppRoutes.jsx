
import {
  Routes,
  Route,
  Navigate,
} from "react-router-dom";

import AppLayout from "../layouts/AppLayout";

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

      {/* Shared application layout */}

      <Route element={<AppLayout />}>

        {/* Default route */}

        <Route
          index
          element={
            <Navigate
              to="/dashboard"
              replace
            />
          }
        />

        {/* Dashboard */}

        <Route
          path="dashboard"
          element={<Dashboard />}
        />

        {/* Job applications */}

        <Route
          path="applications"
          element={<Applications />}
        />

        {/* Resume management */}

        <Route
          path="resumes"
          element={<Resumes />}
        />

        {/* AI resume matching */}

        <Route
          path="ai-matching"
          element={<AIMatching />}
        />

        {/* Analytics */}

        <Route
          path="analytics"
          element={<Analytics />}
        />

        {/* User profile */}

        <Route
          path="profile"
          element={<Profile />}
        />

        {/* Application settings */}

        <Route
          path="settings"
          element={<Settings />}
        />

        {/* Unknown routes */}

        <Route
          path="*"
          element={<NotFound />}
        />

      </Route>

    </Routes>
  );
}

export default AppRoutes;
