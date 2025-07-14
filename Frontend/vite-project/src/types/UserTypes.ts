export type UserType = {
  email: string;
  first_name: string;
  last_name: string;
  id: number;
};

export type RegisterUserType = {
  email: string;
  first_name: string;
  last_name: string;
  password: string;
};

export type LoginUserType = {
  email: string;
  password: string;
};

export type LoginUserResponse = {
  token: string;
  user: UserType;
}
