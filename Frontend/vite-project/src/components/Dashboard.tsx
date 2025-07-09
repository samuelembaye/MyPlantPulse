import { useAuth } from "../context/AuthContext.tsx";
import { usePlant } from "../context/PlantContext.tsx";
import { Link } from "react-router-dom";
import { useState, useEffect } from "react";
import type { PlantInfoType } from "../types/PlantInfoType.ts";

import PlantInfoCard from "./Cards/PlantInfoCard.tsx";
import AddPlantForm from "./Forms/AddPlantForm.tsx";
import UpdatePlantForm from "./Forms/UpdatePlantForm.tsx";

const Dashboard: React.FC = () => {
  const { user } = useAuth();
  const { plant, setPlant } = usePlant();

  const [view, setView] = useState<"default" | "add plant" | "update plant">(
    "default"
  );
  const [isLoading, setIsLoading] = useState<boolean>(false);

  const handleUpdate = (plant: PlantInfoType) => {
    setPlant(plant);
    setView("update plant");
  };

  const handleUpdateSuccess = () => {
    setView("default");
  }

  const handleDelete = async (plant: PlantInfoType) => {
    try {
      const response = await fetch(
        `http://localhost:3000/api/plants/${plant.id}`,
        {
          method: "DELETE",
          headers: {
            "Content-Type": "application/json",
          },
        }
      );

      if (!response.ok) {
        throw new Error("Failed to delete plant");
      }

      setView("default");
      getLatestData();
    } catch (error) {
      console.error("Error deleting plant:", error);
    }
  };

  const getLatestData = async () => {
    try {
      setIsLoading(true);
      const response = await fetch("http://localhost:3000/api/?????", {
        method: "GET",
        headers: {
          "Content-Type": "application/json",
        },
      });

      if (!response.ok) {
        throw new Error("Failed to fetch latest data");
      }

      const plant = await response.json();
      setPlant(plant);
    } catch (error) {
      console.error("Error fetching latest data:", error);
      setPlant(null);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    if (user) {
      getLatestData();
    } else {
      setPlant(null);
    }
  }, [user]);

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
            {isLoading && !plant && <p>Loading plant data...</p>}{" "}
            {!isLoading && !plant && (
              <p>No plant data available.</p>
            )}{" "}
            {plant && (
              <PlantInfoCard
                data={plant}
                onUpdate={handleUpdate}
                onDelete={handleDelete}
              />
            )}
            <button
              onClick={getLatestData}
              type="button"
              disabled={isLoading}
              className={`mt-4 px-4 py-2 rounded ${
                isLoading
                  ? "bg-gray-400 cursor-not-allowed"
                  : "bg-blue-500 hover:bg-blue-600 text-white"
              }`}
            >
              {isLoading ? "Updating..." : "Update data"}
            </button>
          </div>
        </>
      )}

      {view === "add plant" && (
        <AddPlantForm />
      )}

      {view === "update plant" && plant && (
        <UpdatePlantForm onSuccess={handleUpdateSuccess}/>
      )}
    </div>
  );
};

export default Dashboard;
