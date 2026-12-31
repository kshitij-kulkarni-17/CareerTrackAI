
import { Link } from "react-router-dom";

import FormInput from "../../components/forms/FormInput";
import PasswordInput from "../../components/forms/PasswordInput";
import FormAlert from "../../components/forms/FormAlert";
import SubmitButton from "../../components/forms/SubmitButton";

import useAuthForm from "../../hooks/useAuthForm";

import {
  validateRegister,
  normalizeAuthValues,
} from "../../utils/authValidation";

import { simulateRegister } from "../../services/authDemo";

const INITIAL_VALUES = {
  first_name: "",
  last_name: "",
  email: "",
  password: "",
  confirm_password: "",
};

function Register() {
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
    validate: validateRegister,

    onSubmit: (formValues) => {
      const normalized =
        normalizeAuthValues(formValues);

      return simulateRegister({
        email: normalized.email,
      });
    },
  });

  return (
    <section>

      <div className="mb-6">

        <h1 className="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
          Create your account
        </h1>

        <p className="mt-2 text-sm text-slate-500">
          Start organizing your job search with
          CareerTrack AI.
        </p>

      </div>

      <div className="mb-6">

        <FormAlert
          type="info"
          message="Demo mode: use sample credentials. No real account will be created."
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

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">

          <FormInput
            label="First name"
            name="first_name"
            value={values.first_name}
            onChange={handleChange}
            placeholder="John"
            autoComplete="given-name"
            error={errors.first_name}
            maxLength={150}
            required
            disabled={isLoading}
          />

          <FormInput
            label="Last name"
            name="last_name"
            value={values.last_name}
            onChange={handleChange}
            placeholder="Doe"
            autoComplete="family-name"
            error={errors.last_name}
            maxLength={150}
            required
            disabled={isLoading}
          />

        </div>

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
          placeholder="Create a password"
          autoComplete="new-password"
          hint="Use at least 8 characters. Avoid common passwords."
          error={errors.password}
          required
          disabled={isLoading}
        />

        <PasswordInput
          label="Confirm password"
          name="confirm_password"
          value={values.confirm_password}
          onChange={handleChange}
          placeholder="Re-enter your password"
          autoComplete="new-password"
          error={errors.confirm_password}
          required
          disabled={isLoading}
        />

        <SubmitButton
          isLoading={isLoading}
          loadingText="Creating account..."
        >
          Create Account
        </SubmitButton>

      </form>

      <p className="mt-6 text-center text-sm text-slate-500">

        Already have an account?{" "}

        <Link
          to="/login"
          className="font-semibold text-teal-700 hover:underline"
        >
          Sign in
        </Link>

      </p>

    </section>
  );
}

export default Register;
