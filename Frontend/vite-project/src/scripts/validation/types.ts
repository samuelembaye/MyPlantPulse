export type ValidationResult<T> = {
  valid: boolean;
  errors: Partial<Record<keyof T, string>>;
};

export type Validator<T> = (data: T) => ValidationResult<T>;

export type RegisterForm = {
    username: string;
    password: string;
    confirmPassword: string;
};

export type LoginForm = {
    username: string;
    password: string;
}