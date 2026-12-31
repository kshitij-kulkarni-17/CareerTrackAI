
import { Link, useLocation } from "react-router-dom";
import {
  Menu,
  ChevronRight,
  LogIn,
} from "lucide-react";

import { NAVIGATION_ITEMS } from "../../constants/navigation";

function Navbar({ onMenuClick }) {

  const location = useLocation();

  const currentPage = NAVIGATION_ITEMS.find(
    (item) =>
      location.pathname === item.path ||
      location.pathname.startsWith(
        `${item.path}/`
      )
  );

  const pageTitle =
    currentPage?.label || "Page Not Found";

  return (
    <header className="sticky top-0 z-20 flex h-16 items-center justify-between gap-3 border-b border-slate-200 bg-white px-4 sm:px-6">

      {/* Left section */}

      <div className="flex min-w-0 items-center gap-3">

        <button
          type="button"
          onClick={onMenuClick}
          aria-label="Open navigation menu"
          aria-haspopup="dialog"
          aria-controls="mobile-navigation"
          className="rounded-lg p-2 text-slate-600 hover:bg-slate-100 focus-visible:ring-2 focus-visible:ring-teal-500 lg:hidden"
        >
          <Menu size={23} />
        </button>

        {/* Breadcrumb */}

        <nav
          aria-label="Breadcrumb"
          className="flex min-w-0 items-center gap-2 text-sm"
        >

          <Link
            to="/dashboard"
            className="hidden text-slate-500 hover:text-teal-700 sm:inline"
          >
            Workspace
          </Link>

          <ChevronRight
            size={15}
            aria-hidden="true"
            className="hidden shrink-0 text-slate-400 sm:block"
          />

          <span
            aria-current="page"
            className="truncate font-semibold text-slate-800"
          >
            {pageTitle}
          </span>

        </nav>

      </div>

      {/* Right section */}

      <Link
        to="/login"
        className="
          inline-flex shrink-0 items-center gap-2
          rounded-lg bg-teal-700 px-4 py-2
          text-sm font-medium text-white
          transition-colors hover:bg-teal-800
          focus-visible:ring-2
          focus-visible:ring-teal-500
          focus-visible:ring-offset-2
        "
      >

        <LogIn
          size={17}
          aria-hidden="true"
        />

      Sign In

      </Link>

    </header>
  );
}

export default Navbar;
