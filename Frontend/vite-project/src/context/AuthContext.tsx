import { createContext, useContext, useEffect, useMemo, useState } from "react";
import { getCurrentUser } from "../api/user.ts";
import type { UserType } from "../types/UserTypes.ts";

interface AuthContextType {
  user: UserType | null;
  refreshUser: () => Promise<void>;
  isAuthenticated: boolean;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

interface AuthProviderProps {
  children: React.ReactNode;
}

const AuthProvider = ({ children }: AuthProviderProps) => {
  const [user, setUser] = useState<UserType | null>(null);
  const [isAuthenticated, setIsAuthenticated] = useState<boolean>(false);

  const fetchUser = async () => {
    /*
    try {
      // Check if we have a token stored
      const token = localStorage.getItem('token');
      const userId = localStorage.getItem('user_id');
      
      if (!token || !userId) {
        setUser(null);
        setIsAuthenticated(false);
        return;
      }

      const response = await getCurrentUser();
      setUser(response);
      setIsAuthenticated(true);
    } catch (error) {
      console.error("Failed to fetch user:", error);
      // Clear invalid tokens
      localStorage.removeItem('token');
      localStorage.removeItem('user_id');
      setUser(null);
      setIsAuthenticated(false);
    }
      */
    // Simulate fetching user and update state
    const mockUser = {
      userID: "12345",
      email: "asdf@asdf.asdf",
      first_name: "John",
      last_name: "Doe",
    };
    setUser(mockUser);
  };

  const logout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user_id');
    setUser(null);
    setIsAuthenticated(false);
  };

  useEffect(() => {
    fetchUser();
  }, []);

  const contextValue = useMemo<AuthContextType>(
    () => ({
      user,
      refreshUser: fetchUser,
      isAuthenticated,
      logout,
    }),
    [user, isAuthenticated]
  );

  return (
    <AuthContext.Provider value={contextValue}>{children}</AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
};

export default AuthProvider;
