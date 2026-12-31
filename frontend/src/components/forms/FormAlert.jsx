
import {
  AlertCircle,
  CheckCircle2,
  Info,
} from "lucide-react";

const ALERT_CONFIG = {
  error: {
    icon: AlertCircle,
    className:
      "border-red-200 bg-red-50 text-red-700",
  },
  success: {
    icon: CheckCircle2,
    className:
      "border-green-200 bg-green-50 text-green-700",
  },
  info: {
    icon: Info,
    className:
      "border-blue-200 bg-blue-50 text-blue-700",
  },
};

function FormAlert({
  type = "error",
  message,
}) {
  if (!message) {
    return null;
  }

  const config =
    ALERT_CONFIG[type] || ALERT_CONFIG.info;

  const Icon = config.icon;

  return (
    <div
      role={type === "error" ? "alert" : "status"}
      className={`
        flex items-start gap-3 rounded-lg
        border p-3 text-sm
        ${config.className}
      `}
    >

      <Icon
        size={19}
        aria-hidden="true"
        className="mt-0.5 shrink-0"
      />

      <p className="min-w-0 break-words">
        {message}
      </p>

    </div>
  );
}

export default FormAlert;
