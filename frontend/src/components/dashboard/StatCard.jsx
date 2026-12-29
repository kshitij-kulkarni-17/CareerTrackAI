
import Card from "../ui/Card";

const colors = {
  blue: "text-blue-700",
  teal: "text-teal-700",
  purple: "text-purple-700",
  green: "text-green-700",
};

function StatCard({
  title,
  value,
  color = "blue",
}) {
  return (
    <Card>
      <p className="text-sm font-medium text-slate-500">
        {title}
      </p>

      <p
        className={`
          mt-3 text-3xl font-bold
          ${colors[color] ?? colors.blue}
        `}
      >
        {value}
      </p>
    </Card>
  );
}

export default StatCard;
