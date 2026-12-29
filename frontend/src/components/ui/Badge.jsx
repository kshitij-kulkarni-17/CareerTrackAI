
import { JOB_STATUSES } from "../../constants/jobStatuses";

function Badge({ status }) {
  const config = JOB_STATUSES[status] ?? {
    label: status || "Unknown",
    className: "bg-slate-100 text-slate-700",
  };

  return (
    <span
      className={`
        inline-flex items-center
        rounded-full px-3 py-1
        text-xs font-medium
        ${config.className}
      `}
    >
      {config.label}
    </span>
  );
}

export default Badge;
