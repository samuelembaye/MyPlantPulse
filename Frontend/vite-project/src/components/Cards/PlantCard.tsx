import type {
  PlantType,
  UpdatePlantType,
  DeletePlantType,
} from "../../types/PlantTypes.ts";
import { useEffect, useState } from "react";
import AIResponseCard from "./AIResponseCard.tsx";
import WaterLevelCard from "./WaterLevelCard.tsx";

import Card from "@mui/material/Card";
import CardContent from "@mui/material/CardContent";
import Typography from "@mui/material/Typography";
import Button from "@mui/material/Button";
import CardActions from "@mui/material/CardActions";
import Box from "@mui/material/Box";

type PlantCardProps =
  | {
      data: PlantType;
      showActions: true;
      onUpdate: (data: UpdatePlantType) => void;
      onWaterPlant: (data: PlantType) => void;
      onDelete: (data: DeletePlantType) => void;
    }
  | {
      data: PlantType;
      showActions?: false | undefined;
      onUpdate?: never;
      onWaterPlant?: never;
      onDelete?: never;
    };

const PlantCard = ({
  data,
  showActions,
  onUpdate,
  onWaterPlant,
  onDelete,
}: PlantCardProps) => {
  const [waterLevel, setWaterLevel] = useState<number | null>(null);
  const [AIResponse, setAIResponse] = useState<string | null>(null);
  const [loadingAI, setLoadingAI] = useState(false);
  const [AIError, setAIError] = useState<string | null>(null);

  const handleAICalled = async () => {
    setLoadingAI(true);
    setAIError(null);

    try {
      const response = "Your plant is fine for 2-3 more days.";
      setAIResponse(response);
    } catch (err) {
      console.error("AI request failed:", err);
      setAIError("Failed to get AI feedback.");
    } finally {
      setLoadingAI(false);
    }
  };

  const handleUpdate = () => {
    if (!onUpdate) return;
    const updateData: UpdatePlantType = {
      id: data.id,
      name: data.name,
      species: data.species ?? undefined,
      care_level: data.care_level ?? undefined,
      light_requirements: data.light_requirements ?? undefined,
      water_frequency: data.water_frequency ?? undefined,
      notes: data.notes ?? undefined,
      location: data.location ?? undefined,
      last_watered: data.last_watered ?? undefined,
    };
    onUpdate(updateData);
  };

  useEffect(() => {
    // Fix water level parsing
  }, [data]);

  return (
    <Card
      sx={{
        width: "100%",
        display: "flex",
        flexDirection: "column",
        minWidth: 0,
        transition: "border-color 0.2s ease",
      }}
    >
      <CardContent sx={{ flexGrow: 1 }}>
        <Typography gutterBottom sx={{ color: "text.secondary", fontSize: 14 }}>
          {data.species || "Unknown species"}
        </Typography>
        <Typography variant="h5" component="div">
          {data.name}
        </Typography>
        <Typography variant="body2">
          Care Level: {data.care_level || "Not specified"}
          <br />
          Light: {data.light_requirements || "Not specified"}
          <br />
          Water Frequency:{" "}
          {data.water_frequency
            ? `Every ${data.water_frequency} days`
            : "Not specified"}
          <br />
          Last Watered:{" "}
          {data.last_watered
            ? new Date(data.last_watered).toLocaleDateString()
            : "Never"}
          <br />
          Location: {data.location || "Not specified"}
        </Typography>
      </CardContent>
      <Box sx={{ px: 2, pb: 1 }}>
        {AIResponse ? (
          <AIResponseCard data={AIResponse} />
        ) : (
          <Button
            size="small"
            variant="contained"
            onClick={handleAICalled}
            disabled={loadingAI}
          >
            {loadingAI ? "Loading..." : "Get AI Feedback"}
          </Button>
        )}
        {AIError && (
          <Typography color="error" variant="body2" sx={{ mt: 1 }}>
            {AIError}
          </Typography>
        )}
      </Box>

      {waterLevel !== null ? <WaterLevelCard level={waterLevel} /> : <></>}
      {showActions && (
        <CardActions>
          <Box
            sx={{
              display: "flex",
              justifyContent: "center",
              gap: 2,
              width: "100%",
              px: 2,
            }}
          >
            <Button size="small" color="primary" onClick={handleUpdate}>
              Update Plant
            </Button>
            <Button size="small" color="secondary" onClick={() => onWaterPlant(data)}>
              Water Plant
            </Button>
            <Button
              size="small"
              color="error"
              onClick={() => onDelete({ id: data.id })}
            >
              Delete Plant
            </Button>
          </Box>
        </CardActions>
      )}
    </Card>
  );
};

export default PlantCard;
