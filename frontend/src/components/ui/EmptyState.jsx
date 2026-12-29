
function EmptyState({
  title = "No applications found",
  description = "Try changing your search or filters.",
}) {
  return (
    <div
      role="status"
      className="
        rounded-xl border border-dashed
        border-slate-300 bg-white
        px-6 py-12 text-center
      "
    >
      <h3 className="text-lg font-semibold text-slate-800">
        {title}
      </h3>

      <p className="mt-2 text-sm text-slate-500">
        {description}
      </p>
    </div>
  );
}

export default EmptyState;
