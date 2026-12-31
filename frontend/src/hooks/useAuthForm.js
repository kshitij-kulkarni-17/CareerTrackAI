
import { useRef, useState } from "react";

export default function useAuthForm({
  initialValues,
  validate,
  onSubmit,
}) {
  const [values, setValues] =
    useState(initialValues);

  const [errors, setErrors] =
    useState({});

  const [isLoading, setIsLoading] =
    useState(false);

  const [submitError, setSubmitError] =
    useState("");

  const [successMessage, setSuccessMessage] =
    useState("");

  const [hasSubmitted, setHasSubmitted] =
    useState(false);

  const submissionLock = useRef(false);

  function handleChange(event) {
    const { name, value } = event.target;

    const nextValues = {
      ...values,
      [name]: value,
    };

    setValues(nextValues);

    setSubmitError("");
    setSuccessMessage("");

    if (hasSubmitted) {
      setErrors(validate(nextValues));
    }
  }

  async function handleSubmit(event) {
    event.preventDefault();

    if (submissionLock.current) {
      return;
    }

    setHasSubmitted(true);
    setSubmitError("");
    setSuccessMessage("");

    const validationErrors = validate(values);

    setErrors(validationErrors);

    if (Object.keys(validationErrors).length > 0) {
      return;
    }

    submissionLock.current = true;
    setIsLoading(true);

    try {
      const response = await onSubmit(values);

      setSuccessMessage(response.message);

      // Clear sensitive fields after success.

      setValues((previous) => ({
        ...previous,
        ...("password" in previous
          ? { password: "" }
          : {}),
        ...("confirm_password" in previous
          ? { confirm_password: "" }
          : {}),
      }));

      setErrors({});
      setHasSubmitted(false);

    } catch (error) {
      setSubmitError(
        error instanceof Error
          ? error.message
          : "Something went wrong. Please try again."
      );

    } finally {
      submissionLock.current = false;
      setIsLoading(false);
    }
  }

  return {
    values,
    errors,
    isLoading,
    submitError,
    successMessage,
    handleChange,
    handleSubmit,
  };
}
