import api from "./api.ts";
import type {
  PlantType,
  AddPlantType,
  UpdatePlantType,
  DeletePlantType,
} from "../types/PlantTypes.ts";

export const getAllPlants = async (): Promise<PlantType[]> => {
  try {
    const response = await api.get("/plants");
    return response.data;
  } catch (error) {
    console.error("Failed to fetch plants:", error);
    throw new Error("Unable to load plants. Please try again.");
  }
};

export const addPlant = async (data: AddPlantType) => {
  try {
    const response = await api.post("/plants", data);
    return response.data;
  } catch (error) {
    throw new Error("Failed to add plant");
  }
};

export const updatePlant = async (data: UpdatePlantType) => {
  try {
    const response = await api.put(`/plants/${data.id}`, data);
    return response.data;
  } catch (error) {
    throw new Error("Failed to update plant");
  }
};

export const deletePlant = async (data: DeletePlantType) => {
  try {
    await api.delete(`/plants/${data.id}`);
  } catch (error) {
    throw new Error("Failed to delete plant");
  }
};

export const waterPlant = async (plantId: string, wateredAt?: Date): Promise<PlantType> => {
  try {
    const response = await api.post(`/plants/${plantId}/water`, {
      watered_at: wateredAt || new Date()
    });
    return response.data;
  } catch (error) {
    throw new Error("Failed to water plant");
  }
};