import React from 'react';
import ReactDOM from 'react-dom/client';
import AuthProvider from './context/AuthContext.tsx';
import { createBrowserRouter, RouterProvider } from 'react-router-dom';

import App from './App.jsx';
import HomePage from './pages/HomePage.tsx';
import ProfilePage from './pages/ProfilePage.tsx';
import DashboardPage from './components/Dashboard/Dashboard.tsx';
import LoginPage from './pages/LoginPage.tsx';
import RegisterPage from './pages/RegisterPage.tsx';
import ErrorPage from './pages/ErrorPage.tsx';

const router = createBrowserRouter([
  {
    path: '/',
    element: <App />,
    errorElement: <ErrorPage />,
    children: [
      {
        index: true,
        element: <HomePage />,
      },
      {
        path: "login",
        element: <LoginPage />,
      },
      {
        path: "register",
        element: <RegisterPage />
      },
      {
        path: "profile",
        element: <ProfilePage />
      },
      {
        path: "dashboard",
        element: <DashboardPage />,
      }
    ],
  }
]);

ReactDOM.createRoot(document.getElementById('root')!).render(
  <AuthProvider>
  <React.StrictMode>
    <RouterProvider router={router} />
  </React.StrictMode>
  </AuthProvider>
)