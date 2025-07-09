import { useForm } from "react-hook-form";
import type { SubmitHandler } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";

const schema = z.object({
  name: z.string().min(1, "Plant name is required"),
  type: z.string().min(1, "Plant type is required"),
});

type FormFields = z.infer<typeof schema>;

const AddPlantForm = () => {
  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm<FormFields>({ resolver: zodResolver(schema) });

  const onSubmit: SubmitHandler<FormFields> = async (formData) => {
    const plantData = {
      name: formData.name,
      type: formData.type,
    };

    try {
      const response = await fetch("http://localhost:3000/api/add-plant", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(plantData),
      });

      if (!response.ok) {
        const errorData = await response
          .json()
          .catch(() => ({ message: "Unknown error" }));
        throw new Error(
          errorData.message || `HTTP error! status: ${response.status}`
        );
      }

      console.log("Plant added successfully:", plantData);
    } catch (error) {
      console.error("Error adding plant:", error);
      handleError("root", "Failed to add plant. Please try again.");
    }
  };

    const handleError = (field: keyof FormFields | "root", message: string) => {
    setError(field, {
      type: "manual",
      message: message,
    })
  };

  return (
    <div className="container mx-auto p-4 mt-12 flex flex-col items-center justify-center text-gray-700">
      <form
        onSubmit={handleSubmit(onSubmit)}
        className="w-full max-w-md px-4 py-6 bg-white"
      >
        <h2 className="text-2xl font-semibold mb-4">Add a new plant</h2>
        <input
          {...register("name", {
            required: "Plant name is required",
          })}
          type="text"
          placeholder="Plant Name"
          className="mb-2 p-2 appearance-none block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
        />
        {errors.name && (
          <div className="text-red-500">{errors.name.message}</div>
        )}
        ;
        <input
          {...register("type", {
            required: "Plant type is required",
          })}
          type="text"
          placeholder="Plant Type"
          className="mb-2 p-2 appearance-none block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
        />
        {errors.type && (
          <div className="text-red-500">{errors.type.message}</div>
        )}
        <button
          className="w-full bg-gray-800 text-white p-2 rounded font-semibold hover:bg-gray-900 cursor-pointer"
          disabled={isSubmitting}
          type="submit"
        >
          {isSubmitting ? "Calling server..." : "Add Plant"}
        </button>
        {errors.root && (
          <div className="text-red-500">{errors.root.message}</div>
        )}
      </form>
    </div>
  );
};

export default AddPlantForm;
