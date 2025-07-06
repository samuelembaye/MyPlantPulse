import httpx
import json
import os
from typing import Dict, Any, Optional, List, AsyncGenerator
import logging
import asyncio

logger = logging.getLogger(__name__)

class GeminiService:
    """Service for interacting with Google Gemini API"""
    
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")  # Note: corrected spelling
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")
        
        self.base_url = "https://generativelanguage.googleapis.com/v1beta"
        self.model = "gemini-2.0-flash"
    
    async def generate(
        self, 
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        stream: bool = False
    ) -> Dict[str, Any]:
        """Generate a response from Gemini API"""
        try:
            # Prepare the request payload according to Gemini API format
            contents = []
            
            # Add system message if provided (as a user message with instruction)
            if system:
                contents.append({
                    "parts": [{"text": f"System: {system}\n\nUser: {prompt}"}]
                })
            else:
                contents.append({
                    "parts": [{"text": prompt}]
                })
            
            # Prepare the request payload
            payload = {
                "contents": contents,
                "generationConfig": {
                    "temperature": temperature,
                }
            }
            
            # Add max_tokens if specified
            if max_tokens:
                payload["generationConfig"]["maxOutputTokens"] = max_tokens
            
            # Prepare headers
            headers = {
                "Content-Type": "application/json",
                "X-goog-api-key": self.api_key
            }
            
            # Make the API call
            url = f"{self.base_url}/models/{self.model}:generateContent"
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    url,
                    headers=headers,
                    json=payload,
                    timeout=30.0
                )
                
                response.raise_for_status()
                result = response.json()
                
                # Extract the generated text from Gemini response format
                if "candidates" in result and len(result["candidates"]) > 0:
                    candidate = result["candidates"][0]
                    if "content" in candidate and "parts" in candidate["content"]:
                        text = candidate["content"]["parts"][0]["text"]
                        
                        return {
                            "message": {
                                "content": text
                            },
                            "model": self.model,
                            "total_duration": None  # Gemini doesn't provide this
                        }
                
                raise Exception("Unexpected response format from Gemini API")
                
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error from Gemini API: {e.response.status_code} - {e.response.text}")
            raise Exception(f"Gemini API error: {e.response.status_code}")
        except Exception as e:
            logger.error(f"Error generating response from Gemini: {str(e)}")
            raise

    async def list_models(self) -> List[str]:
        """List available Gemini models"""
        try:
            headers = {
                "X-goog-api-key": self.api_key
            }
            
            url = f"{self.base_url}/models"
            
            async with httpx.AsyncClient() as client:
                response = await client.get(url, headers=headers)
                response.raise_for_status()
                result = response.json()
                
                models = []
                if "models" in result:
                    for model in result["models"]:
                        if "name" in model:
                            # Extract model name (remove the "models/" prefix)
                            model_name = model["name"].replace("models/", "")
                            models.append(model_name)
                
                return models
                
        except Exception as e:
            logger.error(f"Error listing Gemini models: {str(e)}")
            raise

# Keep backward compatibility
AIService = GeminiService