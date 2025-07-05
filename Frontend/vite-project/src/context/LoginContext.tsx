import * as React from 'react';

interface LoginContextType {
    isLoggedIn: boolean,
    logIn: () => void;
    logOut: () => void;
}

export const LoginContext = React.createContext<LoginContextType | null>(null);