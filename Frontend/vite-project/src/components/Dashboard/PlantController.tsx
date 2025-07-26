import type { PlantType } from "../../types/PlantTypes.ts";
import { useState } from "react";
import { waterPlant } from "../../api/plant.ts";
import PlantCard from "../Cards/PlantCard.tsx";

interface PlantControllerProps {
  data: PlantType;
  returnToDashboard: () => void;
}

const PlantController = ({ data, returnToDashboard }: PlantControllerProps) => {
  const [loading, setLoading] = useState<boolean>(false);
  const [plantData, setPlantData] = useState<PlantType>(data);
  const [newPlantData, setNewPlantData] = useState<PlantType | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleWaterRequest = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await waterPlant(plantData.id.toString(), new Date());
      setNewPlantData(response);
    } catch (error) {
      console.error("Error watering plant:", error);
      setError("Failed to water plant. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: "1rem" }}>
      <div
        style={{
          display: "flex",
          gap: "1rem",
          flexWrap: "wrap",
          alignItems: "flex-start",
        }}
      >
        <div style={{ flex: 1 }}>
          <PlantCard data={plantData} showActions={false} />
        </div>

        <div style={{ flex: 1 }}>
          {!newPlantData && !error && (
            <div>
              <button
                onClick={handleWaterRequest}
                disabled={loading}
                style={{
                  padding: "0.75rem 1.5rem",
                  backgroundColor: loading ? "#ccc" : "#4CAF50",
                  color: "white",
                  border: "none",
                  borderRadius: "6px",
                  cursor: loading ? "not-allowed" : "pointer",
                  fontSize: "1rem",
                }}
              >
                {loading ? "Watering..." : "Water Plant"}
              </button>
            </div>
          )}

          {error && (
            <div
              style={{
                color: "red",
                backgroundColor: "#ffe5e5",
                padding: "1rem",
                borderRadius: "6px",
                fontSize: "1rem",
              }}
            >
              {error}
            </div>
          )}

          {newPlantData && (
            <div>
              <PlantCard data={newPlantData} showActions={false} />
            </div>
          )}
        </div>
      </div>
      <div style={{ marginTop: "2rem", textAlign: "center" }}>
        <button
          onClick={returnToDashboard}
          style={{
            padding: "0.75rem 1.5rem",
            backgroundColor: "#1976d2",
            color: "white",
            border: "none",
            borderRadius: "6px",
            cursor: "pointer",
            fontSize: "1rem",
          }}
        >
          ← Return to Dashboard
        </button>
      </div>
    </div>
  );
};

export default PlantController;
