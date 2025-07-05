import type { LoginForm, ValidationResult, Validator } from "./types.ts";

export const loginValidator: Validator<LoginForm> = (data) => {
  const errors: ValidationResult<LoginForm>["errors"] = {};

  if (!data.username) {
    errors.username = "Username is required.";
  }

  if (!data.password) {
    errors.password = "Password is required.";
  }

  return {
    valid: Object.keys(errors).length === 0,
    errors,
  };
};
