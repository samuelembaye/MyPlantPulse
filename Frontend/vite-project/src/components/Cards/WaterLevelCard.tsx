import Water0 from "../../assets/WaterLevels/Water0.png";
import Water25 from "../../assets/WaterLevels/Water25.png";
import Water50 from "../../assets/WaterLevels/Water50.png";
import Water75 from "../../assets/WaterLevels/Water75.png";
import Water100 from "../../assets/WaterLevels/Water100.png";
import { useEffect, useState } from "react";

const imageMap: Record<number, string> = {
  0: Water0,
  25: Water25,
  50: Water50,
  75: Water75,
  100: Water100,
};

type WaterLevelCardProps = {
  level: number;
};

const WaterLevelCard = ({ level }: WaterLevelCardProps) => {
  const [waterLevel, setWaterLevel] = useState<number | null>(null);

  useEffect(() => {
    if (level < 0 || level > 100) {
      setWaterLevel(null);
      return;
    }

    if (level <= 15) setWaterLevel(0);
    else if (level <= 35) setWaterLevel(25);
    else if (level <= 65) setWaterLevel(50);
    else if (level <= 85) setWaterLevel(75);
    else setWaterLevel(100);
  }, [level]);

  return (
    <>
      {waterLevel !== null ? (
        <img
          src={imageMap[waterLevel]}
          alt={`Water level: ${waterLevel}`}
          className="water-level-image"
        />
      ) : (
        <p>No water data</p>
      )}
    </>
  );
};

export default WaterLevelCard;