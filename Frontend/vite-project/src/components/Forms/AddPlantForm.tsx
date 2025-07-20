import { useForm } from "react-hook-form";
import type { SubmitHandler } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import type { AddPlantType } from "../../types/PlantTypes.ts";
import { addPlant } from "../../api/plant.ts";

const schema = z.object({
  name: z.string().min(1, "Plant name is required"),
  species: z.string().optional(),
  care_level: z.string().optional(),
  light_requirements: z.string().optional(),
  water_frequency: z.string().optional(),
  notes: z.string().optional(),
  location: z.string().optional(),
});

type FormFields = z.infer<typeof schema>;

type AddPlantFormProps = {
  onSuccess: () => void;
}

const AddPlantForm = ({onSuccess}: AddPlantFormProps) => {
  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm<FormFields>({ resolver: zodResolver(schema) });

  const onSubmit: SubmitHandler<FormFields> = async (formData) => {
    try {
      const plantData: AddPlantType = {
        name: formData.name,
        species: formData.species || undefined,
        care_level: formData.care_level || undefined,
        light_requirements: formData.light_requirements || undefined,
        water_frequency: formData.water_frequency ? parseInt(formData.water_frequency) : undefined,
        notes: formData.notes || undefined,
        location: formData.location || undefined,
      };
      await addPlant(plantData);
      console.log("Plant added successfully:", plantData);
      if (onSuccess) onSuccess();
    } catch (error) {
      console.error("Error adding plant:", error);
      setError("root", {
        type: "manual",
        message: "Failed to add plant. Please try again.",
      });
    }
  };

  return (
    <div className="container mx-auto p-4 mt-12 flex flex-col items-center justify-center text-gray-700">
      <form
        onSubmit={handleSubmit(onSubmit)}
        className="w-full max-w-md px-4 py-6 bg-white"
      >
        <h2 className="text-2xl font-semibold mb-4">Add a new plant</h2>
        <input
          {...register("name")}
          type="text"
          placeholder="Plant Name"
          className="mb-2 p-2 appearance-none block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
        />
        {errors.name && (
          <div className="text-red-500 text-sm mb-2">{errors.name.message}</div>
        )}

        <input
          {...register("species")}
          type="text"
          placeholder="Species (e.g., Monstera deliciosa)"
          className="mb-2 p-2 appearance-none block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
        />

        <select
          {...register("care_level")}
          className="mb-2 p-2 appearance-none block w-full bg-gray-200 rounded border focus:border-teal-500"
        >
          <option value="">Select Care Level</option>
          <option value="Easy">Easy</option>
          <option value="Medium">Medium</option>
          <option value="Hard">Hard</option>
        </select>

        <input
          {...register("light_requirements")}
          type="text"
          placeholder="Light Requirements (e.g., Bright indirect light)"
          className="mb-2 p-2 appearance-none block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
        />

        <input
          {...register("water_frequency")}
          type="number"
          placeholder="Water every X days"
          className="mb-2 p-2 appearance-none block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
        />

        <input
          {...register("location")}
          type="text"
          placeholder="Location (e.g., Living room window)"
          className="mb-2 p-2 appearance-none block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
        />

        <textarea
          {...register("notes")}
          placeholder="Additional notes"
          className="mb-2 p-2 appearance-none block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
          rows={3}
        />
        <button
          className="w-full bg-gray-800 text-white p-2 rounded font-semibold hover:bg-gray-900 cursor-pointer disabled:opacity-50"
          disabled={isSubmitting}
          type="submit"
        >
          {isSubmitting ? "Adding Plant..." : "Add Plant"}
        </button>
        {errors.root && (
          <div className="text-red-500">{errors.root.message}</div>
        )}
      </form>
    </div>
  );
};

export default AddPlantForm;

