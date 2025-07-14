import axios from 'axios';
import { createContext, useContext, useEffect, useMemo, useState } from 'react';
import type { JwtPayload } from 'jwt-decode';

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

const AuthProvider = ( { children }: AuthProviderProps) => {
    const [user, setUser] = useState<CustomJwtPayload | null>(null);

    const fetchUser = async () => {
        try {
            const response = await axios.get('/auth/me', {
                withCredentials: true,
            });
            setUser(response.data);
        } catch (error) {
            setUser(null);
        }
    }

    useEffect(() => {
        fetchUser();
    }, []);

    const contextValue = useMemo<AuthContextType>(() => ({
        user,
        refreshUser: fetchUser,
    }), [user]);

    return ( 
        <AuthContext.Provider value={contextValue}>
            {children}
        </AuthContext.Provider>
    );

}

export const useAuth = () => {
    const context = useContext(AuthContext);
    if (context === undefined) {
        throw new Error("useAuth must be used within an AuthProvider");
    }
    return context;
};

export default AuthProvider;