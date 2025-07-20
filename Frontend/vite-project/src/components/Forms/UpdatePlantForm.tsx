import { useForm } from "react-hook-form";
import type { SubmitHandler } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import { updatePlant } from "../../api/plant.ts";
import type { UpdatePlantType } from "../../types/PlantTypes.ts";

const schema = z.object({
  name: z.string().min(1, "Plant name is required"),
  type: z.string().min(1, "Plant type is required"),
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
  } = useForm<FormFields>({ resolver: zodResolver(schema),
    defaultValues: {
      name: oldPlantData.name,
      type: oldPlantData.type,
    }
   });

  const onSubmit: SubmitHandler<FormFields> = async (data) => {
    const updatedPlantData: UpdatePlantType = {
      id: oldPlantData.id,
      name: data.name,
      type: data.type,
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
        <input
          {...register("name", {
            required: "Plant name is required",
          })}
          type="text"
          placeholder="Name"
          className="mb-2 p-2 block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
        />
        {errors.name && (
          <div className="text-red-500">{errors.name.message}</div>
        )}
        <input
          {...register("type", {
            required: "Plant type is required",
          })}
          type="text"
          placeholder="Type"
          className="mb-2 p-2 block w-full bg-gray-200 placeholder-gray-900 rounded border focus:border-teal-500"
        />
        {errors.type && (
          <div className="text-red-500">{errors.type.message}</div>
        )}
        <button
          className="w-full bg-gray-800 text-white p-2 rounded font-semibold hover:bg-gray-900 cursor-pointer"
          disabled={isSubmitting}
          type="submit"
        >
          {isSubmitting ? "Calling server..." : "Update"}
        </button>
        {errors.root && (
          <div className="text-red-500">{errors.root.message}</div>
        )}
      </form>
    </div>
  );
};

export default UpdatePlantForm;
