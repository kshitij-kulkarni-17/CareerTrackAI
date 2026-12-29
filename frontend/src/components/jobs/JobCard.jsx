
import Card from "../ui/Card";
import Badge from "../ui/Badge";

function JobCard({ job }) {
  return (
    <Card className="transition-shadow hover:shadow-md">

      <div className="flex flex-wrap items-start justify-between gap-3">

        <div className="min-w-0">

          <h3 className="break-words text-lg font-semibold text-slate-900">
            {job.job_title}
          </h3>

          <p className="mt-1 text-sm font-medium text-slate-600">
            {job.company_name}
          </p>

        </div>

        <Badge status={job.status} />

      </div>

      <div className="mt-4 flex flex-wrap gap-3 text-sm text-slate-500">

        <span>
          {job.location || "Location not specified"}
        </span>

        <span className="capitalize">
          {job.work_mode?.replaceAll("_", " ") || "Not specified"}
        </span>

      </div>

      <div className="mt-4 border-t border-slate-100 pt-3">

        <p className="text-sm text-slate-500">

          Priority:{" "}

          <span className="font-medium capitalize text-slate-700">
            {job.priority}
          </span>

        </p>

      </div>

    </Card>
  );
}

export default JobCard;
