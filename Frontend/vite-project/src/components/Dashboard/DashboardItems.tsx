import { useState, useEffect } from "react";
import { getAllPlants } from "../../api/plant.ts";

import PlantCard from "../Cards/PlantCard";
import type { PlantType, UpdatePlantType, DeletePlantType } from "../../types/PlantTypes.ts";

type DashboardItemsProps = {
  onUpdatePlant: (plantData: UpdatePlantType) => void;
  onDeletePlant: (plantData: DeletePlantType) => void;
};

const DashboardItems = ( { onUpdatePlant, onDeletePlant } : DashboardItemsProps) => {
  const [items, setItems] = useState<PlantType[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(false);

  useEffect(() => {
    const fetchPlants = async () => {
      setIsLoading(true);

      try {
        const data = await getAllPlants();

        setItems(data);
      } catch (error) {
        console.error("Error fetching plants:", error);
        setItems([]);
      } finally {
        setIsLoading(false);
      }
    };

    fetchPlants();
  }, []);

  return (
    <>
      {!isLoading && items.length !== 0 ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
          {items.map((item) => (
            <PlantCard
              key={item.id}
              data={item}
              onUpdate={onUpdatePlant}
              onDelete={onDeletePlant}
            />
          ))}
        </div>
      ) : null}
    </>
  );
};

export default DashboardItems;
