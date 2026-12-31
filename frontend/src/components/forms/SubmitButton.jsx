
import { LoaderCircle } from "lucide-react";

function SubmitButton({
  children,
  isLoading = false,
  loadingText = "Please wait...",
  disabled = false,
}) {
  return (
    <button
      type="submit"
      disabled={disabled || isLoading}
      aria-busy={isLoading}
      className="
        flex w-full items-center justify-center
        gap-2 rounded-lg bg-teal-700
        px-5 py-3 text-sm font-semibold
        text-white transition-colors
        hover:bg-teal-800
        focus-visible:outline-none
        focus-visible:ring-2
        focus-visible:ring-teal-500
        focus-visible:ring-offset-2
        disabled:cursor-not-allowed
        disabled:opacity-60
      "
    >

      {isLoading && (
        <LoaderCircle
          size={19}
          aria-hidden="true"
          className="animate-spin motion-reduce:animate-none"
        />
      )}

      {isLoading ? loadingText : children}

    </button>
  );
}

export default SubmitButton;
