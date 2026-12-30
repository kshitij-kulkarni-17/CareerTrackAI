
import Card from "./Card";
import PageHeader from "./PageHeader";

function PlaceholderPage({
  title,
  description,
  icon: Icon,
  message = "This module will be implemented in an upcoming development phase.",
}) {
  return (
    <section>

      <PageHeader
        title={title}
        description={description}
      />

      <Card className="py-16 text-center">

        <div className="mx-auto mb-5 flex h-16 w-16 items-center justify-center rounded-2xl bg-teal-50 text-teal-700">

          {Icon && (
            <Icon
              size={30}
              aria-hidden="true"
            />
          )}

        </div>

        <h2 className="text-xl font-semibold text-slate-900">
          {title} Module
        </h2>

        <p className="mx-auto mt-3 max-w-md text-sm leading-relaxed text-slate-500">
          {message}
        </p>

        <span className="mt-5 inline-block rounded-full bg-slate-100 px-3 py-1 text-xs font-medium text-slate-600">
          Coming Soon
        </span>

      </Card>

    </section>
  );
}

export default PlaceholderPage;
