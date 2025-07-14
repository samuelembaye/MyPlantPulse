export type PlantType = {
    id: string;
    name: string;
    type: string;
    temperature: number;
    moisture_level: number;
    last_watered: string;
    last_readings: string;
};

export type AddPlantType = {
    name: string;
    type: string;
}

export type UpdatePlantType = {
    id: string;
    name: string;
    type: string;
}

export type DeletePlantType = {
    id: string;
}