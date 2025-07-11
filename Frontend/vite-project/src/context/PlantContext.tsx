import { createContext, useContext, useState } from "react";
import type { ReactNode } from "react";
import type { PlantInfoType } from "../types/PlantTypes";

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

interface PlantProviderProps {
  children: ReactNode;
}

export function PlantProvider({ children }: PlantProviderProps) {
  const [plant, setPlant] = useState<PlantInfoType | null>(null);

  const value = {
    plant,
    setPlant,
  };

  return (
    <PlantContext.Provider value={value}>{children}</PlantContext.Provider>
  );
}
