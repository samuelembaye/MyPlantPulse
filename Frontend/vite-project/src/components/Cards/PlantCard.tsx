import type {
  PlantType,
  UpdatePlantType,
  DeletePlantType,
} from "../../types/PlantTypes.ts";
import AIResponseCard from "./AIResponseCard.tsx";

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
          {data.type}
        </Typography>
        <Typography variant="h5" component="div">
          {data.name}
        </Typography>
        <Typography variant="body2">
          {`Plant data taken at: ${data.last_readings}:`}
          <br />
          {`Temperature: ${data.temperature}°C`}
          <br />
          {`Moisture Level: ${data.moisture_level}`}
          <br />
          {`Last Watered: ${data.last_watered}`}
        </Typography>
        <AIResponseCard />
      </CardContent>
      <CardActions>
        <Box
          sx={{
            display: "flex",
            justifyContent: "space-between",
            width: "100%",
            px: 2,
          }}>
          <Button size="small" color="primary" onClick={() => onUpdate(data)}>
            Update Plant
          </Button>
          <Button size="small" color="error" onClick={() => onDelete(data)}>
            Delete Plant
          </Button>
        </Box>
      </CardActions>
    </Card>
  );
};

export default PlantCard;
