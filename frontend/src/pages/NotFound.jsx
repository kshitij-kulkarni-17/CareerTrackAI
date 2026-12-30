
import { Link } from "react-router-dom";

import {
  ArrowLeft,
  SearchX,
} from "lucide-react";

function NotFound() {
  return (
    <section className="flex min-h-[65vh] flex-col items-center justify-center px-4 text-center">

      <div className="mb-6 flex h-20 w-20 items-center justify-center rounded-2xl bg-teal-50 text-teal-700">

        <SearchX
          size={38}
          aria-hidden="true"
        />

      </div>

      <p className="text-7xl font-bold tracking-tight text-teal-700 sm:text-8xl">
        404
      </p>

      <h1 className="mt-4 text-2xl font-bold text-slate-900 sm:text-3xl">
        Page Not Found
      </h1>

      <p className="mt-3 max-w-md text-sm leading-relaxed text-slate-500">
        The page you are looking for does not exist
        or may have been moved.
      </p>

      <Link
        to="/dashboard"
        className="mt-8 inline-flex items-center gap-2 rounded-lg bg-teal-700 px-5 py-3 text-sm font-medium text-white transition-colors hover:bg-teal-800 focus-visible:ring-2 focus-visible:ring-teal-500 focus-visible:ring-offset-2"
      >

        <ArrowLeft
          size={18}
          aria-hidden="true"
        />

        Back to Dashboard

      </Link>

    </section>
  );
}

export default NotFound;
