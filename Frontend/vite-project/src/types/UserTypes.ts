export type UserType = {
  id: number;
  email: string;
  first_name: string;
  last_name: string;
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
  access_token: string;
  token_type: string;
  user_id: number;
}
