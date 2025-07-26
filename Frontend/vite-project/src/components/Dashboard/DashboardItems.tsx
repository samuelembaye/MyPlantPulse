import { usePlantData } from "../../context/PlantDataContext.tsx";
import { useState, useMemo } from "react";

import PlantCard from "../Cards/PlantCard";
import type {
  PlantType,
  UpdatePlantType,
  DeletePlantType,
} from "../../types/PlantTypes.ts";

type DashboardItemsProps = {
  onUpdatePlant: (plantData: UpdatePlantType) => void;
  onWaterPlant: (plantData: PlantType) => void;
  onDeletePlant: (plantData: DeletePlantType) => void;
};

const DashboardItems = ({
  onUpdatePlant,
  onWaterPlant,
  onDeletePlant,
}: DashboardItemsProps) => {
  const { plants } = usePlantData();
  const [sortOrder, setSortOrder] = useState<"name" | "last watered">("name");

  const sortedPlants = useMemo(() => {
    if (!plants) return [];

    const sorted = [...plants];
    switch (sortOrder) {
      case "name":
        sorted.sort((a, b) => a.name.localeCompare(b.name));
        break;
      case "last watered":
        sorted.sort((a, b) =>
          (a.last_watered ?? "").localeCompare(b.last_watered ?? "")
        );
        break;
      default:
        break;
    }
    return sorted;
  }, [plants, sortOrder]);

  const noPlantsFound = plants === null;

  return (
    <>
      {noPlantsFound ? (
        <p>Loading plants...</p>
      ) : plants.length !== 0 ? (
        <>
          <div>
            <select
              value={sortOrder}
              onChange={(e) =>
                setSortOrder(e.target.value as "name" | "last watered")
              }
            >
              <option value="name">Sort by name</option>
              <option value="last watered">Sort by last watered</option>
            </select>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-2 gap-6 p-4">
            {sortedPlants.map((item) => (
              <div key={item.id}>
                <PlantCard
                  key={item.id}
                  data={item}
                  showActions={true}
                  onUpdate={onUpdatePlant}
                  onWaterPlant={onWaterPlant}
                  onDelete={onDeletePlant}
                />
              </div>
            ))}
          </div>
        </>
      ) : (
        <p>No plants found.</p>
      )}
    </>
  );
};

export default DashboardItems;
