import type { PlantInfoType } from "../../types/PlantInfoType.ts";

import Card from "@mui/material/Card";
import CardContent from "@mui/material/CardContent";
import Typography from "@mui/material/Typography";
import Button from "@mui/material/Button";
import CardActions from "@mui/material/CardActions";

interface PlantInfoCardProps {
  data: PlantInfoType;
  onUpdate: (data: PlantInfoType) => void;
  onDelete: (data: PlantInfoType) => void;
}

const PlantInfoCard = ({ data, onUpdate, onDelete }: PlantInfoCardProps) => {  
  return (
    <Card sx={{ minWidth: 275 }}>
      <CardContent>
        <Typography gutterBottom sx={{ color: "text.secondary", fontSize: 14 }}>
          {data.type}
        </Typography>
        <Typography variant="h5" component="div">
          {data.name}
        </Typography>
        <Typography variant="body2">
          {`Temperature: ${data.temperature}°C`}
          <br />
          {`Moisture Level: ${data.moisture_level}`}
          <br />
          {`Last Watered: ${data.last_watered}`}
        </Typography>
      </CardContent>
      <CardActions>
        <Button
          size="small"
          color="primary"
          onClick={() => onUpdate(data)}
        >
          Update Plant
        </Button>
        <Button
          size="small"
          color="error"
          onClick={() => onDelete(data)}
        >
          Delete Plant
        </Button>
      </CardActions>
    </Card>
  );
};

export default PlantInfoCard;
