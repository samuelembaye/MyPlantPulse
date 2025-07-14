import type { PlantType, AddPlantType, UpdatePlantType, DeletePlantType } from "../types/PlantTypes.ts";


const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

export const getAllPlants = async(): Promise<PlantType[]> => {
    const response = await fetch(`${API_BASE_URL}/getplants`, {
        method: "GET",
        headers: {
            "Content-Type": "application/json",
        },
    });

    if (!response.ok) {
        throw new Error("Failed to fetch plants");
    }

    return response.json();
}

export const addPlant = async (data: AddPlantType) => {
    const response = await fetch(`${API_BASE_URL}/addplant`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify(data),
    });

    if (!response.ok) {
        throw new Error("Failed to add plant");
    }
}

export const updatePlant = async (data: UpdatePlantType) => {
    const response = await fetch(`${API_BASE_URL}/updateplant`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify(data),
    });

    if (!response.ok) {
        throw new Error("Failed to update plant");
    }
}

export const deletePlant = async (data: DeletePlantType) => {
    const response = await fetch(`${API_BASE_URL}/deleteplant`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify(data),
    });

    if (!response.ok) {
        throw new Error("Failed to delete plant");
    }
}