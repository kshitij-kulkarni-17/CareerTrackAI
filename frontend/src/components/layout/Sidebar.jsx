
import { NavLink } from "react-router-dom";
import {
  BriefcaseBusiness,
  X,
} from "lucide-react";

import { NAVIGATION_ITEMS } from "../../constants/navigation";
import { env } from "../../config/env";

function Sidebar({
  onNavigate,
  onClose,
  mobile = false,
}) {
  return (
    <aside className="flex h-full w-full flex-col bg-slate-900 text-white">

      {/* Brand */}

      <div className="flex h-16 shrink-0 items-center justify-between border-b border-slate-800 px-5">

        <div className="flex items-center gap-3">

          <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-teal-600">

            <BriefcaseBusiness
              size={20}
              aria-hidden="true"
            />

          </div>

          <span className="text-lg font-bold">
            {env.appName}
          </span>

        </div>

        {mobile && (
          <button
            type="button"
            onClick={onClose}
            aria-label="Close navigation menu"
            className="rounded-lg p-2 text-slate-300 hover:bg-slate-800 hover:text-white focus-visible:ring-2 focus-visible:ring-teal-400"
          >
            <X size={20} />
          </button>
        )}

      </div>

      {/* Navigation */}

      <nav
        aria-label="Main navigation"
        className="flex-1 overflow-y-auto px-3 py-6"
      >

        <p className="mb-3 px-3 text-xs font-semibold uppercase tracking-wider text-slate-400">
          Workspace
        </p>

        <ul className="space-y-1">

          {NAVIGATION_ITEMS.map((item) => {

            const Icon = item.icon;

            return (
              <li key={item.path}>

                <NavLink
                  to={item.path}
                  onClick={onNavigate}
                  className={({ isActive }) =>
                    `
                    flex items-center gap-3
                    rounded-lg px-3 py-3
                    text-sm font-medium
                    transition-colors
                    focus-visible:outline-none
                    focus-visible:ring-2
                    focus-visible:ring-teal-400

                    ${
                      isActive
                        ? "bg-teal-700 text-white"
                        : "text-slate-300 hover:bg-slate-800 hover:text-white"
                    }
                    `
                  }
                >

                  <Icon
                    size={19}
                    aria-hidden="true"
                    className="shrink-0"
                  />

                  <span>
                    {item.label}
                  </span>

                </NavLink>

              </li>
            );

          })}

        </ul>

      </nav>

      {/* Sidebar footer */}

      <div className="shrink-0 border-t border-slate-800 px-5 py-4">

        <p className="text-sm font-medium text-slate-300">
          CareerTracker AI
        </p>

        <p className="mt-1 text-xs text-slate-500">
          Development Version 0.1.0
        </p>

      </div>

    </aside>
  );
}

export default Sidebar;
