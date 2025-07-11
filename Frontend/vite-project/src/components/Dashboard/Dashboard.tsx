import { useAuth } from "../../context/AuthContext.tsx";
import { useState } from "react";
import type { UpdatePlantType, DeletePlantType } from "../../types/PlantTypes.ts";
import { deletePlant } from "../../api/plant.ts";

import AddPlantForm from "../Forms/AddPlantForm.tsx";
import UpdatePlantForm from "../Forms/UpdatePlantForm.tsx";
import DashboardItems from "./DashboardItems.tsx";

const Dashboard: React.FC = () => {
  const { user } = useAuth();
  const [oldPlantData, setOldPlantData] = useState<UpdatePlantType | null>(null);

  const [view, setView] = useState<"default" | "add plant" | "update plant">(
    "default"
  );

  const handleUpdatePlant = (plantData: UpdatePlantType) => {
    setOldPlantData(plantData);
    setView("update plant");
  }

  const handleDeletePlant = async (plantData: DeletePlantType) => {
    try {
      await deletePlant(plantData);
    } catch (error) {
      handleError("Failed to delete plant. Please try again.");
    }
  }

  const handleUpdateSuccess = () => {
    setOldPlantData(null);
    setView("default");
  }

  const handleError = (error: string) => {
    console.error("Error:", error);
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <header>
        <h1 className="text-2xl font-bold">
          Welcome to your Dashboard, {user?.email}!
        </h1>
      </header>



      {view === "default" && (
        <>
          <div>
            <DashboardItems onUpdatePlant={handleUpdatePlant} onDeletePlant={handleDeletePlant}/>
          </div>
        </>
      )}

      {view === "add plant" && (
        <AddPlantForm />
      )}

      {view === "update plant" && oldPlantData && (
        <UpdatePlantForm oldPlantData={oldPlantData} onSuccess={handleUpdateSuccess}/>
      )}
    </div>
  );
};

export default Dashboard;
