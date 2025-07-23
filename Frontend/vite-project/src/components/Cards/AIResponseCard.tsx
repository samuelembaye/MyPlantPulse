import { useState } from "react";

type AIResponseCardProps = {
  data?: string | null;
}

const AIResponseCard = ( { data }: AIResponseCardProps) => {
  const [result, setResult] = useState<string | null>(data ?? null);
  const [AIResponse, setAIResponse] = useState<string | null>(null);

  return (
    <div>
      {result && AIResponse ? (
        <div className="ai-response-card">
          <h2>AI Response</h2>
          <p>{AIResponse}</p>
        </div>
      ) : (
        <div className="ai-response-card">
          <h2>No AI Response Available</h2>
          <p>Please try again later.</p>
        </div>
      )}
    </div>
  );
};

export default AIResponseCard;
