
import { Link, Outlet } from "react-router-dom";

import {
  BriefcaseBusiness,
  CheckCircle2,
  ArrowLeft,
} from "lucide-react";

import { env } from "../config/env";

const FEATURES = [
  "Track and organize job applications",
  "Manage resumes in one workspace",
  "Prepare for interviews with AI",
  "Understand your job search performance",
];

function AuthLayout() {
  return (
    <div className="grid min-h-dvh bg-slate-50 lg:grid-cols-2">

      {/* Desktop branding panel */}

      <aside className="hidden flex-col justify-between bg-slate-900 p-10 text-white lg:flex xl:p-16">

        <Link
          to="/dashboard"
          className="flex w-fit items-center gap-3"
        >
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-teal-600">

            <BriefcaseBusiness
              size={24}
              aria-hidden="true"
            />

          </div>

          <span className="text-xl font-bold">
            {env.appName}
          </span>
        </Link>

        <div className="max-w-lg">

          <h2 className="text-4xl font-bold leading-tight xl:text-5xl">
            Take control of your career journey.
          </h2>

          <p className="mt-6 leading-relaxed text-slate-300">
            One workspace to organize your job search,
            manage applications and prepare for your
            next opportunity.
          </p>

          <ul className="mt-10 space-y-5">

            {FEATURES.map((feature) => (
              <li
                key={feature}
                className="flex items-center gap-3 text-sm text-slate-200"
              >

                <CheckCircle2
                  size={20}
                  aria-hidden="true"
                  className="shrink-0 text-teal-400"
                />

                {feature}

              </li>
            ))}

          </ul>

        </div>

        <p className="text-xs text-slate-400">
          CareerTrack AI — Development Version
        </p>

      </aside>

      {/* Authentication content */}

      <main className="flex min-w-0 flex-col justify-center px-4 py-8 sm:px-8 lg:px-12">

        <div className="mx-auto w-full max-w-md">

          {/* Mobile branding */}

          <div className="mb-8 flex items-center gap-3 lg:hidden">

            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-teal-700 text-white">

              <BriefcaseBusiness
                size={22}
                aria-hidden="true"
              />

            </div>

            <span className="text-xl font-bold text-slate-900">
              {env.appName}
            </span>

          </div>

          <Link
            to="/dashboard"
            className="mb-6 inline-flex items-center gap-2 text-sm font-medium text-slate-500 hover:text-teal-700"
          >

            <ArrowLeft
              size={16}
              aria-hidden="true"
            />

            Back to demo workspace

          </Link>

          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-8">

            <Outlet />

          </div>

          <p className="mt-6 text-center text-xs leading-relaxed text-slate-500">
            CareerTrack AI — Authentication UI Preview
          </p>

        </div>

      </main>

    </div>
  );
}

export default AuthLayout;
