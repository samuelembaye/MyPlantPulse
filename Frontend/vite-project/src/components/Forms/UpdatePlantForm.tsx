import { useForm } from "react-hook-form";
import type { SubmitHandler } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import { updatePlant } from "../../api/plant.ts";
import type { UpdatePlantType } from "../../types/PlantTypes.ts";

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

type UpdatePlantFormProps = {
  oldPlantData: UpdatePlantType;
  onSuccess: () => void;
};

const UpdatePlantForm = ({ oldPlantData, onSuccess }: UpdatePlantFormProps) => {
  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm<FormFields>({ 
    resolver: zodResolver(schema),
    defaultValues: {
      name: oldPlantData.name || '',
      species: oldPlantData.species || '',
      care_level: oldPlantData.care_level || '',
      light_requirements: oldPlantData.light_requirements || '',
      water_frequency: oldPlantData.water_frequency?.toString() || '',
      notes: oldPlantData.notes || '',
      location: oldPlantData.location || '',
    }
  });

  const onSubmit: SubmitHandler<FormFields> = async (data) => {
    const updatedPlantData: UpdatePlantType = {
      id: oldPlantData.id,
      name: data.name,
      species: data.species || undefined,
      care_level: data.care_level || undefined,
      light_requirements: data.light_requirements || undefined,
      water_frequency: data.water_frequency ? parseInt(data.water_frequency) : undefined,
      notes: data.notes || undefined,
      location: data.location || undefined,
    };

    try {
      await updatePlant(updatedPlantData);

      if (onSuccess) onSuccess();

      console.log("Plant updated successfully:", updatedPlantData);
    } catch (error) {
      console.error("Error updating plant:", error);
      handleError("root", "Failed to update plant. Please try again.");
      return;
    }
  };

  const handleError = (field: keyof FormFields | "root", message: string) => {
    setError(field, {
      type: "manual",
      message: message,
    });
  };

  return (
    <div className="container mx-auto p-4 mt-12 flex flex-col items-center justify-center text-gray-700">
      <form
        onSubmit={handleSubmit(onSubmit)}
        className="w-full max-w-md px-4 py-6 bg-white shadow-md rounded-lg"
      >
        <h2 className="text-2xl font-semibold mb-4">Update Plant</h2>
        
        <input
          {...register("name")}
          type="text"
          placeholder="Plant Name"
          className="mb-2 p-2 block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
        />
        {errors.name && (
          <div className="text-red-500 text-sm mb-2">{errors.name.message}</div>
        )}

        <input
          {...register("species")}
          type="text"
          placeholder="Species"
          className="mb-2 p-2 block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
        />

        <select
          {...register("care_level")}
          className="mb-2 p-2 block w-full bg-gray-200 rounded border focus:border-teal-500"
        >
          <option value="">Select Care Level</option>
          <option value="Easy">Easy</option>
          <option value="Medium">Medium</option>
          <option value="Hard">Hard</option>
        </select>

        <input
          {...register("light_requirements")}
          type="text"
          placeholder="Light Requirements"
          className="mb-2 p-2 block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
        />

        <input
          {...register("water_frequency")}
          type="number"
          placeholder="Water frequency (days)"
          className="mb-2 p-2 block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
        />

        <input
          {...register("location")}
          type="text"
          placeholder="Location"
          className="mb-2 p-2 block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
        />

        <textarea
          {...register("notes")}
          placeholder="Notes"
          className="mb-2 p-2 block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
          rows={3}
        />
        <button
          className="w-full bg-gray-800 text-white p-2 rounded font-semibold hover:bg-gray-900 cursor-pointer disabled:opacity-50"
          disabled={isSubmitting}
          type="submit"
        >
          {isSubmitting ? "Updating..." : "Update Plant"}
        </button>
        
        {errors.root && (
          <div className="text-red-500 text-sm mt-2">{errors.root.message}</div>
        )}
      </form>
    </div>
  );
};

export default UpdatePlantForm;

