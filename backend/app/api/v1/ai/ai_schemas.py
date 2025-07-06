from pydantic import BaseModel
from typing import Optional

class GenerationRequest(BaseModel):
    prompt: str
    system: Optional[str] = None
    temperature: float = 0.7
    max_tokens: Optional[int] = None
    stream: bool = False

class GenerationResponse(BaseModel):
    text: str
    model: str
    total_duration: Optional[float] = None