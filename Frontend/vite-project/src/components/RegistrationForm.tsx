import React, { useState } from "react";
import { registerValidator } from "../scripts/validation/registerValidator.ts";

const RegistrationForm = () => {
  const [formData, setFormData] = useState({
    username: "",
    password: "",
    confirmPassword: "",
  });

  const [errors, setErrors] = useState<{
    username?: string;
    password?: string;
    confirmPassword?: string;
  }>({});

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();

    const result = registerValidator(formData);
    if (result.valid) {
      console.log("Register successful")
      // Call backend here
    } else {
      setErrors(result.errors);
    }
  };

  return (
    <div className="container mx-auto p-4 mt-12 bg-white flex flex-col items-center justify-center text-gray-700">
      <header className="w-10/12 sm:w-8/12 md:w-6/12 lg:w-5/12 xl:w-4/12 mb-4">
        <h1 className="text-4xl font-semibold">Register</h1>
      </header>

      <form
        onSubmit={handleSubmit}
        className="w-full max-w-md px-4"
      >
        <div className="mb-6">
          <input
            className="mb-2 p-2 appearance-none block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
            type="text"
            name="username"
            id="username"
            placeholder="Username"
            value={formData.username}
            onChange={handleChange}
          />
          {errors.username && (
            <p className="text-sm text-red-500">{errors.username}</p>
          )}
        </div>

        <div className="mb-6">
          <input
            className="mb-2 p-2 appearance-none block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
            type="password"
            name="password"
            id="password"
            placeholder="Password"
            value={formData.password}
            onChange={handleChange}
          />
          {errors.password && (
            <p className="text-sm text-red-500">{errors.password}</p>
          )}
        </div>

        <div className="mb-6">
          <input
            className="mb-2 p-2 appearance-none block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
            type="password"
            name="confirmPassword"
            id="confirmPassword"
            placeholder="Confirm Password"
            value={formData.confirmPassword}
            onChange={handleChange}
          />
          {errors.confirmPassword && (
            <p className="text-sm text-red-500">{errors.confirmPassword}</p>
          )}
        </div>

        <div>
          <input
            className="w-full bg-gray-800 text-white p-2 rounded font-semibold hover:bg-gray-900 cursor-pointer"
            type="submit"
            value="Register"
          />
        </div>
      </form>
    </div>
  );
};

export default RegistrationForm;
