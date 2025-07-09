import { createContext, useContext, useState } from "react";
import type { ReactNode } from "react";
import type { PlantInfoType } from "../types/PlantInfoType";

interface PlantContextType {
  plant: PlantInfoType | null;
  setPlant: (plant: PlantInfoType | null) => void;
}

const PlantContext = createContext<PlantContextType | undefined>(undefined);

export function usePlant() {
  const context = useContext(PlantContext);
  if (!context) {
    throw new Error("usePlant must be used within a PlantProvider");
  }
  return context;
}

export function PlantProvider({ children }: { children: ReactNode }) {
  const [plant, setPlant] = useState<PlantInfoType | null>(null);

  return (
    <PlantContext.Provider value={{ plant, setPlant }}>
      {children}
    </PlantContext.Provider>
  );
}
