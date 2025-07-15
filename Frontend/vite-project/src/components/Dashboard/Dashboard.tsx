import { useState } from "react";
import type {
  UpdatePlantType,
  DeletePlantType,
} from "../../types/PlantTypes.ts";
import { deletePlant } from "../../api/plant.ts";
import { useAuth } from "../../context/AuthContext.tsx";
import { usePlantData } from "../../context/PlantDataContext.tsx";

import AddPlantForm from "../Forms/AddPlantForm.tsx";
import UpdatePlantForm from "../Forms/UpdatePlantForm.tsx";
import DashboardItems from "./DashboardItems.tsx";

const Dashboard: React.FC = () => {
  const { user } = useAuth();
  const { refreshUserPlants } = usePlantData();
  const [oldPlantData, setOldPlantData] = useState<UpdatePlantType | null>(
    null
  );

  const [view, setView] = useState<"default" | "add plant" | "update plant">(
    "default"
  );

  const handleAddPlant = () => {
    setView("add plant");
  };

  const handleUpdatePlant = (plantData: UpdatePlantType) => {
    setOldPlantData(plantData);
    setView("update plant");
  };

  const handleDeletePlant = async (plantData: DeletePlantType) => {
    try {
      await deletePlant(plantData);
      await refreshUserPlants();
    } catch (error) {
      handleError("Failed to delete plant with ID: " + plantData.id);
    }
  };

  const handleUpdateSuccess = async () => {
    await refreshUserPlants();
    setOldPlantData(null);
    setView("default");
  };

  const handleError = (error: string) => {
    console.error("Error:", error);
  };

  return (
    <div className="container mx-auto px-4 py-8">
      <header>
        <h1 className="text-2xl font-bold">
          Welcome to your Dashboard, {user?.email}!
        </h1>
      </header>
      <div>
        {view === "default" && (
          <>
            <div>
              <DashboardItems
                onUpdatePlant={handleUpdatePlant}
                onDeletePlant={handleDeletePlant}
              />
            </div>

            <button
              className="mt-4 px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600"
              onClick={handleAddPlant}
            >
              Add Plant
            </button>
          </>
        )}

        {view === "add plant" && (
          <AddPlantForm
            onSuccess={async () => {
              await refreshUserPlants();
              setView("default");
            }}
          />
        )}
        {view === "update plant" && oldPlantData && (
          <UpdatePlantForm
            oldPlantData={oldPlantData}
            onSuccess={handleUpdateSuccess}
          />
        )}
      </div>
    </div>
  );
};

export default Dashboard;
