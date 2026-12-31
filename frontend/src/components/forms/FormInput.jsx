
import { useId } from "react";

function FormInput({
  label,
  name,
  type = "text",
  value,
  onChange,
  placeholder,
  error,
  hint,
  autoComplete,
  required = false,
  disabled = false,
  maxLength,
}) {
  const id = useId();

  const descriptionId = error
    ? `${id}-error`
    : hint
      ? `${id}-hint`
      : undefined;

  return (
    <div className="space-y-1.5">

      <label
        htmlFor={id}
        className="block text-sm font-medium text-slate-700"
      >
        {label}

        {required && (
          <span className="ml-1 text-red-500">*</span>
        )}
      </label>

      <input
        id={id}
        name={name}
        type={type}
        value={value}
        onChange={onChange}
        placeholder={placeholder}
        autoComplete={autoComplete}
        required={required}
        disabled={disabled}
        maxLength={maxLength}
        aria-invalid={Boolean(error)}
        aria-describedby={descriptionId}
        className={`
          w-full rounded-lg border bg-white
          px-4 py-3 text-sm text-slate-900
          outline-none transition-colors
          placeholder:text-slate-400
          disabled:cursor-not-allowed
          disabled:bg-slate-100
          ${
            error
              ? "border-red-500 focus:ring-2 focus:ring-red-100"
              : "border-slate-300 focus:border-teal-500 focus:ring-2 focus:ring-teal-100"
          }
        `}
      />

      {error ? (
        <p
          id={`${id}-error`}
          className="text-xs text-red-600"
        >
          {error}
        </p>
      ) : hint ? (
        <p
          id={`${id}-hint`}
          className="text-xs text-slate-500"
        >
          {hint}
        </p>
      ) : null}

    </div>
  );
}

export default FormInput;
