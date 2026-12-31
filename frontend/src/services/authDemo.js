
function delay(milliseconds) {
  return new Promise((resolve) => {
    setTimeout(resolve, milliseconds);
  });
}

export async function simulateLogin({ email }) {
  await delay(1200);

  if (email === "error@example.com") {
    throw new Error(
      "Simulated login request failed. Please try again."
    );
  }

  return {
    message:
      "Login form validated successfully. Real authentication will be enabled on Day 14.",
  };
}

export async function simulateRegister({ email }) {
  await delay(1200);

  if (email === "error@example.com") {
    throw new Error(
      "Simulated registration request failed. Please try again."
    );
  }

  return {
    message:
      "Registration form validated successfully. No real account has been created.",
  };
}
