export type PlantType = {
    id: number;
    name: string;
    species: string | null;
    care_level: string | null;
    light_requirements: string | null;
    water_frequency: number | null;
    notes: string | null;
    location: string | null;
    created_at: string;
    updated_at: string;
    last_watered: string | null;
    user_id: number;
};

export type AddPlantType = {
    name: string;
    species?: string;
    care_level?: string;
    light_requirements?: string;
    water_frequency?: number;
    notes?: string;
    location?: string;
}

export type UpdatePlantType = {
    id: number;
    name?: string;
    species?: string;
    care_level?: string;
    light_requirements?: string;
    water_frequency?: number;
    notes?: string;
    location?: string;
    last_watered?: string;
}

export type DeletePlantType = {
    id: number;
}