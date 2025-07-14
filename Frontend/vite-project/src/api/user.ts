import type { LoginUserType, RegisterUserType } from "../types/UserTypes.ts";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

export async function loginUser(data: LoginUserType) {
  const response = await fetch(`${API_BASE_URL}/auth/login`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(data),
    credentials: "include",
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({ message: "Unknown error" }));
    throw new Error(errorData.message || `HTTP error! status: ${response.status}`);
  }
}

export async function registerUser(data: RegisterUserType) {
    const response = await fetch(`${API_BASE_URL}/auth/register`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(data),
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({ message: "Unknown error" }));
    throw new Error(errorData.message || `HTTP error! status: ${response.status}`);
  }
}

export async function logoutUser(): Promise<boolean> {
  try {
    const response = await fetch(`${API_BASE_URL}/auth/logout`, {
      method: "POST",
      credentials: "include",
    });
    
    if (!response.ok){
      console.warn("Logout failed: ", response.status);
      return false;
    }

    return true;
  } catch (error){
    console.error("Logout request failed: ", error);
    return false;
  }
}