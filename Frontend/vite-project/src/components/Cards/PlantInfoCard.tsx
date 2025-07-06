type PlantInfo = {
    name: string;
    timestamp: string;
    temperature: number;
    moisture_level: number;
};

interface PlantInfoCardProps {
    data: PlantInfo;
}

const PlantInfoCard = ({ data }: PlantInfoCardProps) => {

    return (
        <div className="container card">
            <header>
                <h2>{data.name}</h2>
            </header>
            <div>
                <p>Latest reading: {data.timestamp}</p>
                <p>Temperature: {data.temperature}</p>
                <p>Moisture: {data.moisture_level}</p>
            </div>
        </div>
    );
};

export default PlantInfoCard;