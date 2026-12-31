
const EMAIL_PATTERN =
  /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function validateEmail(email) {
  const normalizedEmail = email.trim();

  if (!normalizedEmail) {
    return "Email address is required.";
  }

  if (normalizedEmail.length > 254) {
    return "Email address is too long.";
  }

  if (!EMAIL_PATTERN.test(normalizedEmail)) {
    return "Enter a valid email address.";
  }

  return "";
}

export function validateLogin(values) {
  const errors = {};

  const emailError = validateEmail(values.email);

  if (emailError) {
    errors.email = emailError;
  }

  if (!values.password) {
    errors.password = "Password is required.";
  } else if (values.password.length > 128) {
    errors.password = "Password is too long.";
  }

  return errors;
}

export function validateRegister(values) {
  const errors = {};

  const firstName = values.first_name.trim();
  const lastName = values.last_name.trim();

  if (!firstName) {
    errors.first_name = "First name is required.";
  } else if (firstName.length > 150) {
    errors.first_name = "First name is too long.";
  }

  if (!lastName) {
    errors.last_name = "Last name is required.";
  } else if (lastName.length > 150) {
    errors.last_name = "Last name is too long.";
  }

  const emailError = validateEmail(values.email);

  if (emailError) {
    errors.email = emailError;
  }

  if (!values.password) {
    errors.password = "Password is required.";
  } else if (values.password.length < 8) {
    errors.password =
      "Password must contain at least 8 characters.";
  } else if (values.password.length > 128) {
    errors.password =
      "Password cannot exceed 128 characters.";
  }

  if (!values.confirm_password) {
    errors.confirm_password =
      "Please confirm your password.";
  } else if (
    values.confirm_password !== values.password
  ) {
    errors.confirm_password =
      "Passwords do not match.";
  }

  return errors;
}

export function normalizeAuthValues(values) {
  const normalized = {
    ...values,
    email: values.email.trim().toLowerCase(),
  };

  if ("first_name" in values) {
    normalized.first_name =
      values.first_name.trim();
  }

  if ("last_name" in values) {
    normalized.last_name =
      values.last_name.trim();
  }

  return normalized;
}
