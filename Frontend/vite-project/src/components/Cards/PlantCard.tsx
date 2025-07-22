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

interface PlantCardProps {
  data: PlantType;
  onUpdate: (data: UpdatePlantType) => void;
  onDelete: (data: DeletePlantType) => void;
}

const PlantCard = ({ data, onUpdate, onDelete }: PlantCardProps) => {
  const [waterLevel, setWaterLevel] = useState<number | null>(null);

  const handleUpdate = () => {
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
      <AIResponseCard />
      {waterLevel !== null ? <WaterLevelCard level={waterLevel} /> : <></>}
      <CardActions>
        <Box
          sx={{
            display: "flex",
            justifyContent: "space-between",
            width: "100%",
            px: 2,
          }}
        >
          <Button size="small" color="primary" onClick={handleUpdate}>
            Update Plant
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
    </Card>
  );
};

export default PlantCard;
