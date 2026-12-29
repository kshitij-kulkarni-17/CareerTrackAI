
import { useState } from "react";

import Button from "../components/ui/Button";
import StatCard from "../components/dashboard/StatCard";
import JobList from "../components/jobs/JobList";

import { mockJobs } from "../data/mockJobs";
import { JOB_STATUSES } from "../constants/jobStatuses";
import { env } from "../config/env";

function Dashboard() {

  const [search, setSearch] = useState("");

  const [statusFilter, setStatusFilter] =
    useState("all");

  // Dashboard statistics

  const totalApplications = mockJobs.length;

  const appliedApplications = mockJobs.filter(
    (job) => job.status === "applied"
  ).length;

  const interviewApplications = mockJobs.filter(
    (job) => job.status === "interview"
  ).length;

  const offerApplications = mockJobs.filter(
    (job) => job.status === "offer"
  ).length;

  // Normalize the search query

  const searchQuery = search.trim().toLowerCase();

  // Filter applications

  const filteredJobs = mockJobs.filter((job) => {

    const matchesSearch = [
      job.company_name,
      job.job_title,
      job.location,
    ].some((value) =>
      (value || "")
        .toLowerCase()
        .includes(searchQuery)
    );

    const matchesStatus =
      statusFilter === "all" ||
      job.status === statusFilter;

    return matchesSearch && matchesStatus;

  });

  function handleResetFilters() {

    setSearch("");

    setStatusFilter("all");

  }

  return (

    <div className="min-h-screen bg-slate-50">

      {/* Application header */}

      <header className="border-b border-slate-800 bg-slate-900 text-white">

        <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-5 sm:px-6">

          <h1 className="text-xl font-bold">
            {env.appName}
          </h1>

          <span className="text-sm text-slate-300">
            Dashboard
          </span>

        </div>

      </header>

      {/* Main content */}

      <main className="mx-auto max-w-7xl px-4 py-8 sm:px-6">

        <section className="mb-8">

          <h2 className="text-3xl font-bold text-slate-900">
            Job Dashboard
          </h2>

          <p className="mt-2 text-slate-500">
            Track and manage your job applications.
          </p>

        </section>

        {/* Statistics */}

        <section
          aria-label="Application statistics"
          className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4"
        >

          <StatCard
            title="Total Applications"
            value={totalApplications}
            color="blue"
          />

          <StatCard
            title="Applied"
            value={appliedApplications}
            color="teal"
          />

          <StatCard
            title="Interviews"
            value={interviewApplications}
            color="purple"
          />

          <StatCard
            title="Offers"
            value={offerApplications}
            color="green"
          />

        </section>

        {/* Applications section */}

        <section className="mt-10">

          <div className="mb-5 flex flex-wrap items-center justify-between gap-3">

            <h2 className="text-xl font-semibold text-slate-900">
              Job Applications
            </h2>

            <span
              aria-live="polite"
              className="text-sm text-slate-500"
            >
              Showing {filteredJobs.length} of{" "}
              {totalApplications} applications
            </span>

          </div>

          {/* Search and filters */}

          <div className="mb-6 flex flex-col gap-3 rounded-xl border border-slate-200 bg-white p-4 sm:flex-row sm:items-end">

            <div className="flex-1">

              <label
                htmlFor="job-search"
                className="mb-1 block text-sm font-medium text-slate-700"
              >
                Search applications
              </label>

              <input
                id="job-search"
                type="search"
                value={search}
                onChange={(event) =>
                  setSearch(event.target.value)
                }
                placeholder="Company, role or location..."
                className="
                  w-full rounded-lg
                  border border-slate-300
                  px-4 py-2 text-sm
                  outline-none
                  focus:border-teal-500
                  focus:ring-2 focus:ring-teal-200
                "
              />

            </div>

            <div>

              <label
                htmlFor="status-filter"
                className="mb-1 block text-sm font-medium text-slate-700"
              >
                Status
              </label>

              <select
                id="status-filter"
                value={statusFilter}
                onChange={(event) =>
                  setStatusFilter(event.target.value)
                }
                className="
                  w-full rounded-lg
                  border border-slate-300
                  bg-white px-4 py-2
                  text-sm
                  focus:border-teal-500
                  focus:outline-none
                  focus:ring-2 focus:ring-teal-200
                  sm:w-44
                "
              >

                <option value="all">
                  All statuses
                </option>

                {Object.entries(JOB_STATUSES).map(
                  ([value, config]) => (

                    <option
                      key={value}
                      value={value}
                    >
                      {config.label}
                    </option>

                  )
                )}

              </select>

            </div>

            <Button
              variant="secondary"
              onClick={handleResetFilters}
            >
              Reset Filters
            </Button>

          </div>

          {/* Job application list */}

          <JobList jobs={filteredJobs} />

        </section>

        {/* Development information */}

        <footer className="mt-10 border-t border-slate-200 pt-5 text-center text-xs text-slate-500">

          Day 11 — Frontend prototype using mock data.

          {env.isDevelopment && (
            <p className="mt-1">
              Development API: {env.apiBaseUrl}
            </p>
          )}

        </footer>

      </main>

    </div>

  );

}

export default Dashboard;
