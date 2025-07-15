import api from './api.ts';
import type { LoginUserType, RegisterUserType } from "../types/UserTypes.ts";

export async function loginUser(data: LoginUserType) {
  try {
    await api.post("auth/login", data);
  } catch (error: any) {
    throw new Error(error.response?.data?.message || "Login failed");
  }
}

export async function registerUser(data: RegisterUserType) {
  try {
    await api.post("/auth/register", data);
  } catch (error: any) {
    throw new Error(error.response?.data?.message || "Registration failed");
  }
}

export async function logoutUser(): Promise<boolean> {
  try {
    await api.post("/auth/logout");
    return true;
  } catch (error) {
    console.error("Logout error:", error);
    return false;
  }
}

export async function getCurrentUser() {
  try {
    const response = await api.get("/auth/me");
    return response.data;
  } catch (error) {
    throw new Error("Unable to fetch user data");
  }
}