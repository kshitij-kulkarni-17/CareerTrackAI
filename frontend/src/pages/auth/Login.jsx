
import { Link } from "react-router-dom";

import FormInput from "../../components/forms/FormInput";
import PasswordInput from "../../components/forms/PasswordInput";
import FormAlert from "../../components/forms/FormAlert";
import SubmitButton from "../../components/forms/SubmitButton";

import useAuthForm from "../../hooks/useAuthForm";

import {
  validateLogin,
  normalizeAuthValues,
} from "../../utils/authValidation";

import { simulateLogin } from "../../services/authDemo";

const INITIAL_VALUES = {
  email: "",
  password: "",
};

function Login() {
  const {
    values,
    errors,
    isLoading,
    submitError,
    successMessage,
    handleChange,
    handleSubmit,
  } = useAuthForm({
    initialValues: INITIAL_VALUES,
    validate: validateLogin,

    onSubmit: (formValues) => {
      const normalized =
        normalizeAuthValues(formValues);

      return simulateLogin({
        email: normalized.email,
      });
    },
  });

  return (
    <section>

      <div className="mb-6">

        <h1 className="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
          Welcome back
        </h1>

        <p className="mt-2 text-sm text-slate-500">
          Sign in to your CareerTrack AI workspace.
        </p>

      </div>

      <div className="mb-6">

        <FormAlert
          type="info"
          message="Demo mode: use sample credentials. No real authentication is performed."
        />

      </div>

      <form
        noValidate
        onSubmit={handleSubmit}
        aria-busy={isLoading}
        className="space-y-5"
      >

        <FormAlert
          type="error"
          message={submitError}
        />

        <FormAlert
          type="success"
          message={successMessage}
        />

        <FormInput
          label="Email address"
          name="email"
          type="email"
          value={values.email}
          onChange={handleChange}
          placeholder="john@example.com"
          autoComplete="email"
          error={errors.email}
          maxLength={254}
          required
          disabled={isLoading}
        />

        <PasswordInput
          label="Password"
          name="password"
          value={values.password}
          onChange={handleChange}
          autoComplete="current-password"
          error={errors.password}
          required
          disabled={isLoading}
        />

        <SubmitButton
          isLoading={isLoading}
          loadingText="Signing in..."
        >
          Sign In
        </SubmitButton>

      </form>

      <p className="mt-6 text-center text-sm text-slate-500">

        Don't have an account?{" "}

        <Link
          to="/register"
          className="font-semibold text-teal-700 hover:underline"
        >
          Create account
        </Link>

      </p>

    </section>
  );
}

export default Login;
