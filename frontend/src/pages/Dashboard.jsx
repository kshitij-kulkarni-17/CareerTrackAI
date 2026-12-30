
import { useState } from "react";

import Button from "../components/ui/Button";
import PageHeader from "../components/ui/PageHeader";
import StatCard from "../components/dashboard/StatCard";
import JobList from "../components/jobs/JobList";

import { mockJobs } from "../data/mockJobs";
import { JOB_STATUSES } from "../constants/jobStatuses";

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

  const searchQuery =
    search.trim().toLowerCase();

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
    <section>

      <PageHeader
        title="Job Dashboard"
        description="Track and manage your job applications."
      />

      {/* Statistics */}

      <section
        aria-label="Application statistics"
        className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4"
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

      {/* Job applications */}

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

        <div className="mb-6 flex flex-col gap-3 rounded-xl border border-slate-200 bg-white p-4 md:flex-row md:items-end">

          <div className="min-w-0 flex-1">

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
              className="w-full rounded-lg border border-slate-300 px-4 py-2 text-sm outline-none focus:border-teal-500 focus:ring-2 focus:ring-teal-200"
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
              className="w-full rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm focus:border-teal-500 focus:outline-none focus:ring-2 focus:ring-teal-200 md:w-40"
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

        <JobList jobs={filteredJobs} />

      </section>

      <p className="mt-8 text-center text-xs text-slate-500">
        Development prototype using mock application data.
      </p>

    </section>
  );
}

export default Dashboard;
