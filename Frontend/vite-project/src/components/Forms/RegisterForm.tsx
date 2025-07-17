import { useForm } from "react-hook-form";
import { useNavigate } from "react-router-dom";
import type { SubmitHandler } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import { registerUser } from "../../api/user.ts";
import type { RegisterUserType } from "../../types/UserTypes.ts";

const schema = z.object({
  email: z.string().email("Please enter a valid email address"),
  first_name: z.string().min(1, "First name is required").max(255),
  last_name: z.string().min(1, "Last name is required").max(255),
  password: z.string().min(8, "Password must be at least 8 characters").max(255),
  confirmPassword: z.string().min(1, "Please confirm your password"),
});

type FormFields = z.infer<typeof schema>;

const RegisterForm = () => {
  const navigate = useNavigate();

  const {
    register,
    handleSubmit,
    setError,
    clearErrors,
    formState: { errors, isSubmitting },
  } = useForm<FormFields>({ resolver: zodResolver(schema) });

  const onSubmit: SubmitHandler<FormFields> = async (data) => {
    if (!checkPasswordMatch(data.password, data.confirmPassword)) {
      return;
    }

    const registeredUser: RegisterUserType = {
      email: data.email,
      first_name: data.first_name,
      last_name: data.last_name,
      password: data.password,
    };

    try {
      await registerUser(registeredUser);
      
      // Navigate to login page with success message
      navigate("/login", { 
        state: { 
          message: "Registration successful! Please log in with your credentials." 
        } 
      });
    } catch (error) {
      setError("root", {
        type: "manual",
        message: error instanceof Error ? error.message : "Registration failed. Please try again.",
      });
    }
  };

  const checkPasswordMatch = (password: string, confirmPassword: string) => {
    if (password !== confirmPassword) {
      setError("confirmPassword", {
        type: "manual",
        message: "Passwords do not match.",
      });
      return false;
    } else {
      clearErrors("confirmPassword");
      return true;
    }
  };

  return (
    <div className="container mx-auto p-4 mt-12 bg-white flex flex-col items-center justify-center text-gray-700">
      <header className="w-10/12 sm:w-8/12 md:w-6/12 lg:w-5/12 xl:w-4/12 mb-4">
        <h1 className="text-4xl font-semibold">Register</h1>
      </header>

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
          {...register("first_name")}
          type="text"
          placeholder="First Name"
          className="mb-2 p-2 appearance-none block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
        />
        {errors.first_name && (
          <div className="text-red-500 text-sm mb-2">{errors.first_name.message}</div>
        )}

        <input
          {...register("last_name")}
          type="text"
          placeholder="Last Name"
          className="mb-2 p-2 appearance-none block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
        />
        {errors.last_name && (
          <div className="text-red-500 text-sm mb-2">{errors.last_name.message}</div>
        )}

        <input
          {...register("password")}
          type="password"
          placeholder="Password (min 8 characters)"
          className="mb-2 p-2 appearance-none block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
        />
        {errors.password && (
          <div className="text-red-500 text-sm mb-2">{errors.password.message}</div>
        )}

        <input
          {...register("confirmPassword")}
          type="password"
          placeholder="Confirm Password"
          className="mb-2 p-2 appearance-none block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
        />
        {errors.confirmPassword && (
          <div className="text-red-500 text-sm mb-2">{errors.confirmPassword.message}</div>
        )}

        <button
          className="w-full bg-gray-800 text-white p-2 rounded font-semibold hover:bg-gray-900 cursor-pointer disabled:opacity-50"
          disabled={isSubmitting}
          type="submit"
        >
          {isSubmitting ? "Creating Account..." : "Register"}
        </button>
        
        {errors.root && (
          <div className="text-red-500 text-sm mt-2">{errors.root.message}</div>
        )}
      </form>
    </div>
  );
};

export default RegisterForm;
