
import JobCard from "./JobCard";
import EmptyState from "../ui/EmptyState";

function JobList({ jobs = [] }) {

  if (jobs.length === 0) {
    return (
      <EmptyState
        title="No applications found"
        description="Try changing your search or status filter."
      />
    );
  }

  return (
    <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">

      {jobs.map((job) => (
        <JobCard
          key={job.id}
          job={job}
        />
      ))}

    </div>
  );
}

export default JobList;
