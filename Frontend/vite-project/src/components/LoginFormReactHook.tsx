import { useForm } from "react-hook-form";
import type { SubmitHandler } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";

const schema = z.object({
  email: z.string(),
  password: z.string(),
});

type FormFields = z.infer<typeof schema>;

const LoginFormReactHook = () => {
  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm<FormFields>({ resolver: zodResolver(schema) });

  const onSubmit: SubmitHandler<FormFields> = async () => {
    try {
      await new Promise((resolve) => setTimeout(resolve, 5000));
      throw new Error();
      // Call backend here
    } catch (error) {
        setError("root", {
            message: "Invalid email or password.",
        });
      // Handle error here
    }
  };

  return (
    <div className="container mx-auto p-4 mt-12 bg-white flex flex-col items-center justify-center text-gray-700">
      <header className="w-10/12 sm:w-8/12 md:w-6/12 lg:w-5/12 xl:w-4/12 mb-4">
        <h1 className="text-4xl font-semibold">Login</h1>
      </header>

      <form onSubmit={handleSubmit(onSubmit)} className="w-full max-w-md px-4">
        <input
          {...register("email", {
            required: "Email is required.",
          })}
          type="text"
          placeholder="Email"
          className="mb-2 p-2 appearance-none block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
        />
        {errors.email && (
          <div className="text-red-500">{errors.email.message}</div>
        )}

        <input
          {...register("password", {
            required: "Password is required.",
          })}
          type="password"
          placeholder="Password"
          className="mb-2 p-2 appearance-none block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
        />
        {errors.password && (
          <div className="text-red-500">{errors.password.message}</div>
        )}

        <button
          className="w-full bg-gray-800 text-white p-2 rounded font-semibold hover:bg-gray-900 cursor-pointer"
          disabled={isSubmitting}
          type="submit"
        >
          {isSubmitting ? "Logging in..." : "Login"}
        </button>
        {errors.root && (
          <div className="text-red-500">{errors.root.message}</div>
        )}
      </form>
    </div>
  );
};

export default LoginFormReactHook;
