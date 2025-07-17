import api from './api.ts';
import type { LoginUserType, RegisterUserType, LoginUserResponse } from "../types/UserTypes.ts";

export async function loginUser(data: LoginUserType): Promise<LoginUserResponse> {
  try {
    // Backend expects OAuth2 form data format
    const formData = new FormData();
    formData.append('username', data.email);
    formData.append('password', data.password);
    
    const response = await api.post("/token", formData, {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
    });
    
    // Store the token
    if (response.data.access_token) {
      localStorage.setItem('token', response.data.access_token);
      localStorage.setItem('user_id', response.data.user_id.toString());
    }
    
    return response.data;
  } catch (error: any) {
    throw new Error(error.response?.data?.detail || "Login failed");
  }
}

export async function registerUser(data: RegisterUserType) {
  try {
    const response = await api.post("/user", {
      email: data.email,
      first_name: data.first_name,
      last_name: data.last_name,
      password: data.password
    });
    return response.data;
  } catch (error: any) {
    throw new Error(error.response?.data?.detail || "Registration failed");
  }
}

export async function logoutUser(): Promise<boolean> {
  try {
    const token = localStorage.getItem('token');
    if (token) {
      // Call backend logout endpoint to delete token from database
      await api.delete("/logout");
    }
    return true;
  } catch (error) {
    console.error("Logout error:", error);
    return false;
  } finally {
    // Clear stored data regardless of API call success
    localStorage.removeItem('token');
    localStorage.removeItem('user_id');
  }
}

export async function getCurrentUser() {
  try {
    const userId = localStorage.getItem('user_id');
    
    if (!userId) {
      throw new Error("No user ID found");
    }
    
    const response = await api.get(`/users/${userId}`);
    return response.data;
  } catch (error) {
    // Clear invalid tokens on error
    localStorage.removeItem('token');
    localStorage.removeItem('user_id');
    throw new Error("Unable to fetch user data");
  }
}