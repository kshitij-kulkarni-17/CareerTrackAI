
import {
  useEffect,
  useRef,
} from "react";

import {
  Outlet,
  useLocation,
} from "react-router-dom";

import Sidebar from "../components/layout/Sidebar";
import Navbar from "../components/layout/Navbar";

function AppLayout() {

  const mobileDialogRef = useRef(null);

  const location = useLocation();

  function openMobileSidebar() {

    const dialog = mobileDialogRef.current;

    if (dialog && !dialog.open) {
      dialog.showModal();
    }

  }

  function closeMobileSidebar() {

    const dialog = mobileDialogRef.current;

    if (dialog?.open) {
      dialog.close();
    }

  }

  // Close the mobile drawer when the route changes.

  useEffect(() => {

    const dialog = mobileDialogRef.current;

    if (dialog?.open) {
      dialog.close();
    }

  }, [location.pathname]);

  // Close the mobile drawer when switching
  // to the desktop layout.

  useEffect(() => {

    const mediaQuery = window.matchMedia(
      "(min-width: 1024px)"
    );

    function handleBreakpointChange(event) {

      if (event.matches) {

        const dialog = mobileDialogRef.current;

        if (dialog?.open) {
          dialog.close();
        }

      }

    }

    mediaQuery.addEventListener(
      "change",
      handleBreakpointChange
    );

    return () => {

      mediaQuery.removeEventListener(
        "change",
        handleBreakpointChange
      );

    };

  }, []);

  return (
    <div className="min-h-screen bg-slate-50">

      {/* Desktop sidebar */}

      <div className="fixed inset-y-0 left-0 z-30 hidden w-64 lg:block">

        <Sidebar />

      </div>

      {/* Mobile sidebar */}

      <dialog
        id="mobile-navigation"
        ref={mobileDialogRef}
        aria-label="Navigation menu"
        className="fixed inset-y-0 left-0 m-0 h-dvh max-h-none w-72 max-w-[85vw] border-0 bg-slate-900 p-0 text-white backdrop:bg-black/50"
        onClick={(event) => {

          if (event.target === event.currentTarget) {
            closeMobileSidebar();
          }

        }}
      >

        <Sidebar
          mobile
          onNavigate={closeMobileSidebar}
          onClose={closeMobileSidebar}
        />

      </dialog>

      {/* Main application area */}

      <div className="flex min-h-screen min-w-0 flex-col lg:pl-64">

        <Navbar
          onMenuClick={openMobileSidebar}
        />

        <main
          id="main-content"
          className="mx-auto w-full max-w-7xl flex-1 p-4 sm:p-6 lg:p-8"
        >

          <Outlet />

        </main>

        <footer className="border-t border-slate-200 bg-white px-4 py-4 text-center text-xs text-slate-500">

          CareerTracker AI — Development Workspace

        </footer>

      </div>

    </div>
  );
}

export default AppLayout;
