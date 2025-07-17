import { useForm } from "react-hook-form";
import type { SubmitHandler } from "react-hook-form";
import { useNavigate, useLocation } from "react-router-dom";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import { loginUser } from "../../api/user.ts";
import type { LoginUserType } from "../../types/UserTypes.ts";
import { useAuth } from "../../context/AuthContext.tsx";
import { useEffect } from "react";

const schema = z.object({
  email: z.string().email("Please enter a valid email address"),
  password: z.string().min(1, "Password is required"),
});

type FormFields = z.infer<typeof schema>;

const LoginForm = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const { refreshUser, isAuthenticated } = useAuth();
  
  // Check if there's a success message from navigation (e.g., from registration)
  const successMessage = location.state?.message;

  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm<FormFields>({ resolver: zodResolver(schema) });

  // Redirect if already authenticated
  useEffect(() => {
    if (isAuthenticated) {
      navigate("/dashboard");
    }
  }, [isAuthenticated, navigate]);

  const onSubmit: SubmitHandler<FormFields> = async (data) => {
    const loginData: LoginUserType = {
      email: data.email,
      password: data.password,
    };

    try {
      const response = await loginUser(loginData);
      
      // Token is already stored in localStorage by loginUser function
      // Now refresh the user context to update the auth state
      await refreshUser();
      
      // Navigate to dashboard on successful login
      navigate("/dashboard");
    } catch (error) {
      console.error("Login failed:", error);
      setError("root", {
        type: "manual",
        message: error instanceof Error ? error.message : "Login failed. Please try again.",
      });
    }
  };

  return (
    <div className="container mx-auto p-4 mt-12 bg-white flex flex-col items-center justify-center text-gray-700">
      <header className="w-10/12 sm:w-8/12 md:w-6/12 lg:w-5/12 xl:w-4/12 mb-4">
        <h1 className="text-4xl font-semibold">Login</h1>
      </header>

      {/* Show success message if present */}
      {successMessage && (
        <div className="w-full max-w-md px-4 mb-4">
          <div className="bg-green-100 border border-green-400 text-green-700 px-4 py-3 rounded">
            {successMessage}
          </div>
        </div>
      )}

      <form onSubmit={handleSubmit(onSubmit)} className="w-full max-w-md px-4">
        <input
          {...register("email")}
          type="email"
          placeholder="Email"
          className="mb-2 p-2 appearance-none block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
        />
        {errors.email && (
          <div className="text-red-500 text-sm mb-2">{errors.email.message}</div>
        )}

        <input
          {...register("password")}
          type="password"
          placeholder="Password"
          className="mb-2 p-2 appearance-none block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
        />
        {errors.password && (
          <div className="text-red-500 text-sm mb-2">{errors.password.message}</div>
        )}

        <button
          className="w-full bg-gray-800 text-white p-2 rounded font-semibold hover:bg-gray-900 cursor-pointer disabled:opacity-50"
          disabled={isSubmitting}
          type="submit"
        >
          {isSubmitting ? "Logging in..." : "Login"}
        </button>
        
        {errors.root && (
          <div className="text-red-500 text-sm mt-2">{errors.root.message}</div>
        )}
      </form>
    </div>
  );
};

export default LoginForm;
