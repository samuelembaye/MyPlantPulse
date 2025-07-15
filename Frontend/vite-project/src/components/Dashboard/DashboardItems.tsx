import { usePlantData } from "../../context/PlantDataContext.tsx";

import PlantCard from "../Cards/PlantCard";
import type { UpdatePlantType, DeletePlantType } from "../../types/PlantTypes.ts";

type DashboardItemsProps = {
  onUpdatePlant: (plantData: UpdatePlantType) => void;
  onDeletePlant: (plantData: DeletePlantType) => void;
};


const DashboardItems = ({ onUpdatePlant, onDeletePlant }: DashboardItemsProps) => {
  const { plants } = usePlantData();

  const noPlantsFound = plants === null;

  return (
    <>
      {noPlantsFound ? (
        <p>Loading plants...</p>
      ) : plants.length !== 0 ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
          {plants.map((item) => (
            <PlantCard
              key={item.id}
              data={item}
              onUpdate={onUpdatePlant}
              onDelete={onDeletePlant}
            />
          ))}
        </div>
      ) : (
        <p>No plants found.</p>
      )}
    </>
  );
};

export default DashboardItems;
