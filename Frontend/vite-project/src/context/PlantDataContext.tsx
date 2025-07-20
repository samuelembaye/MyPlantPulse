import { createContext, useContext, useEffect, useMemo, useState } from "react";
import { useAuth } from "./AuthContext.tsx";
import { getAllPlants } from "../api/plant.ts";
import type { PlantType } from "../types/PlantTypes.ts";

interface PlantDataContextType {
  plants: PlantType[] | null;
  refreshUserPlants: () => Promise<void>;
}

const PlantDataContext = createContext<PlantDataContextType | undefined>(
  undefined
);

export const PlantDataProvider = ({
  children,
}: {
  children: React.ReactNode;
}) => {
  const { user } = useAuth();
  const [plants, setPlants] = useState<PlantType[] | null>(null);

  const fetchPlants = async () => {
    /*
        if (!user) {
            setPlants(null);
            return;
        }

        try {
            const response = await getAllPlants();
            setPlants(response);
        } catch (error) {
            console.error("Failed to fetch plants:", error);
            setPlants(null);
        }
        */
    const mockPlants = [
      {
        id: "1",
        name: "Aloe Vera",
        type: "Succulent",
        temperature: 22.5,
        moisture_level: 35,
        last_watered: "2025-07-10T08:30:00Z",
        last_readings: "2025-07-14T16:45:00Z",
      },
      {
        id: "2",
        name: "Snake Plant",
        type: "Evergreen",
        temperature: 21.0,
        moisture_level: 40,
        last_watered: "2025-07-08T09:00:00Z",
        last_readings: "2025-07-14T16:50:00Z",
      },
      {
        id: "3",
        name: "Peace Lily",
        type: "Flowering",
        temperature: 23.1,
        moisture_level: 50,
        last_watered: "2025-07-12T10:15:00Z",
        last_readings: "2025-07-14T17:00:00Z",
      },
      {
        id: "4",
        name: "Spider Plant",
        type: "Air-Purifying",
        temperature: 20.7,
        moisture_level: 45,
        last_watered: "2025-07-09T07:45:00Z",
        last_readings: "2025-07-14T16:40:00Z",
      },
      {
        id: "5",
        name: "Spider Plant",
        type: "Air-Purifying",
        temperature: 20.7,
        moisture_level: 45,
        last_watered: "2025-07-09T07:45:00Z",
        last_readings: "2025-07-14T16:40:00Z",
      },
    ];
    setPlants(mockPlants);
  };

  useEffect(() => {
    if (user) {
      fetchPlants();
    } else {
      setPlants(null);
    }
  }, [user]);

  const refreshUserPlants = async () => {
    try {
      await fetchPlants();
    } catch (error) {
      console.error("Failed to refresh plants:", error);
    }
  };

  const contextValue = useMemo(
    () => ({
      plants,
      refreshUserPlants,
    }),
    [plants]
  );

  return (
    <PlantDataContext.Provider value={contextValue}>
      {children}
    </PlantDataContext.Provider>
  );
};

export const usePlantData = () => {
  const context = useContext(PlantDataContext);
  if (context === undefined) {
    throw new Error("usePlantData must be used within a PlantDataProvider");
  }
  return context;
};
