import { createContext, useContext, useEffect, useMemo, useState } from "react";
import type { JwtPayload } from "jwt-decode";
import { getCurrentUser } from "../api/user.ts";

interface CustomJwtPayload extends JwtPayload {
  userID: string;
  email: string;
  first_name: string;
  last_name: string;
}

interface AuthContextType {
  user: CustomJwtPayload | null;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

interface AuthProviderProps {
  children: React.ReactNode;
}

const AuthProvider = ({ children }: AuthProviderProps) => {
  const [user, setUser] = useState<CustomJwtPayload | null>(null);

  const fetchUser = async () => {
    /*
    try {
      const response = await getCurrentUser();
      setUser(response);
    } catch (error) {
      console.error("Failed to fetch user:", error);
      setUser(null);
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

  useEffect(() => {
    fetchUser();
  }, []);

  const contextValue = useMemo<AuthContextType>(
    () => ({
      user,
      refreshUser: fetchUser,
    }),
    [user]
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
