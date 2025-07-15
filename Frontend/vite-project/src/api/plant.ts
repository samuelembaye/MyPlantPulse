import api from "./api.ts";
import type {
  PlantType,
  AddPlantType,
  UpdatePlantType,
  DeletePlantType,
} from "../types/PlantTypes.ts";

export const getAllPlants = async (): Promise<PlantType[]> => {
  try {
    const response = await api.get("/getallplants");
    return response.data;
  } catch (error) {
    console.error("Failed to fetch plants:", error);
    throw new Error("Unable to load plants. Please try again.");
  }
};

export const addPlant = async (data: AddPlantType) => {
  try {
    await api.post("/addplant", data);
  } catch (error) {
    throw new Error("Failed to add plant");
  }
};

export const updatePlant = async (data: UpdatePlantType) => {
  try {
    await api.post("/updateplant", data);
  } catch (error) {
    throw new Error("Failed to update plant");
  }
};

export const deletePlant = async (data: DeletePlantType) => {
  try {
    await api.post("/deleteplant", data);
  } catch (error) {
    throw new Error("Failed to delete plant");
  }
};
