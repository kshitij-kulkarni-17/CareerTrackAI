
import { useId, useState } from "react";
import { Eye, EyeOff } from "lucide-react";

function PasswordInput({
  label,
  name,
  value,
  onChange,
  placeholder = "Enter your password",
  error,
  hint,
  autoComplete = "current-password",
  required = false,
  disabled = false,
  maxLength = 128,
}) {
  const id = useId();

  const [showPassword, setShowPassword] =
    useState(false);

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

      <div className="relative">

        <input
          id={id}
          name={name}
          type={showPassword ? "text" : "password"}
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
            py-3 pl-4 pr-12 text-sm
            text-slate-900 outline-none
            transition-colors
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

        <button
          type="button"
          disabled={disabled}
          onClick={() =>
            setShowPassword((previous) => !previous)
          }
          aria-label={
            showPassword
              ? "Hide password"
              : "Show password"
          }
          className="absolute inset-y-0 right-0 flex items-center rounded-r-lg px-4 text-slate-500 hover:text-slate-800 focus-visible:ring-2 focus-visible:ring-teal-500 disabled:opacity-50"
        >

          {showPassword ? (
            <EyeOff size={19} aria-hidden="true" />
          ) : (
            <Eye size={19} aria-hidden="true" />
          )}

        </button>

      </div>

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

export default PasswordInput;
