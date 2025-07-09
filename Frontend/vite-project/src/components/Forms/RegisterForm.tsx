import { useForm } from "react-hook-form";
import type { SubmitHandler } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";

const schema = z.object({
  email: z.string().email(),
  first_name: z.string().min(1).max(255),
  last_name: z.string().min(1).max(255),
  password: z.string().min(6).max(255),
  confirmPassword: z.string().min(1),
});

type FormFields = z.infer<typeof schema>;

const RegisterForm = () => {
  const {
    register,
    handleSubmit,
    setError,
    clearErrors,
    formState: { errors, isSubmitting },
  } = useForm<FormFields>({ resolver: zodResolver(schema) });

  const onSubmit: SubmitHandler<FormFields> = async (data) => {
    if (data.password !== data.confirmPassword) {
      handleError("confirmPassword", "Passwords do not match.");
      return;
    } else {
      clearErrors("confirmPassword");
    }

    try {
      // Call backend here
    } catch (error) {
      handleError("root", "Registration failed. Please try again.");
    }
  };

  const handleError = (field: keyof FormFields | "root", message: string) => {
    setError(field, {
      type: "manual",
      message: message,
    })
  }

  return (
    <div className="container mx-auto p-4 mt-12 bg-white flex flex-col items-center justify-center text-gray-700">
      <header className="w-10/12 sm:w-8/12 md:w-6/12 lg:w-5/12 xl:w-4/12 mb-4">
        <h1 className="text-4xl font-semibold">Register</h1>
      </header>

      <form onSubmit={handleSubmit(onSubmit)} className="w-full max-w-md px-4">
        <input
          {...register("email")}
          type="text"
          placeholder="Email"
          className="mb-2 p-2 appearance-none block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
        />
        {errors.email && (
          <div className="text-red-500">{errors.email.message}</div>
        )}

        <input
          {...register("first_name")}
          type="text"
          placeholder="First Name"
          className="mb-2 p-2 appearance-none block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
        />
        {errors.first_name && (
          <div className="text-red-500">{errors.first_name.message}</div>
        )}

        <input
          {...register("last_name")}
          type="text"
          placeholder="Last Name"
          className="mb-2 p-2 appearance-none block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
        />
        {errors.last_name && (
          <div className="text-red-500">{errors.last_name.message}</div>
        )}

        <input
          {...register("password")}
          type="password"
          placeholder="Password"
          className="mb-2 p-2 appearance-none block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
        />
        {errors.password && (
          <div className="text-red-500">{errors.password.message}</div>
        )}

        <input
          {...register("confirmPassword")}
          type="password"
          placeholder="Confirm Password"
          className="mb-2 p-2 appearance-none block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
        />
        {errors.confirmPassword && (
          <div className="text-red-500">{errors.confirmPassword.message}</div>
        )}

        <button
          className="w-full bg-gray-800 text-white p-2 rounded font-semibold hover:bg-gray-900 cursor-pointer"
          disabled={isSubmitting}
          type="submit"
        >
          {isSubmitting ? "Loading..." : "Register"}
        </button>
        {errors.root && (
          <div className="text-red-500">{errors.root.message}</div>
        )}
      </form>
    </div>
  );
};

export default RegisterForm;
