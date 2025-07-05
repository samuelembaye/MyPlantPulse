import type { RegisterForm, ValidationResult, Validator } from './types.ts';

export const registerValidator: Validator<RegisterForm> = (data) => {
  const errors: ValidationResult<RegisterForm>["errors"] = {};

  if (!/^[a-zA-Z0-9 ]{2,20}$/.test(data.username)) {
    errors.username = "Username must be 2–20 characters and contain only letters, numbers, and spaces.";
  }

  if (data.password.length < 8 || data.password.length > 20) {
    errors.password = "Password must be between 8 and 20 characters.";
  } else if (!/\d/.test(data.password)) {
    errors.password = "Password must contain at least one number.";
  }

  if (data.password !== data.confirmPassword) {
    errors.confirmPassword = "Passwords do not match.";
  }

  return {
    valid: Object.keys(errors).length === 0,
    errors,
  };
};