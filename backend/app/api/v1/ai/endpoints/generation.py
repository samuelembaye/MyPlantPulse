from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from typing import Optional, Dict, Any, List
from app.api.v1.ai.services import GeminiService
from app.api.v1.ai.ai_schemas import GenerationRequest, GenerationResponse
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.api.v1.core.models import User, Plant
from app.api.v1.core.schemas import PlantResponse
from app.db_setup import get_db
from app.security import get_current_user
import asyncio
import json
import re

router = APIRouter(tags=["ai"], prefix="/ai")

# Initialize the Gemini service
gemini_service = GeminiService()


@router.post("/generate", response_model=GenerationResponse)
async def generate_text(request: GenerationRequest):
    """Generate text using Gemini model"""
    try:
        response = await gemini_service.generate(
            prompt=request.prompt,
            system=request.system,
            temperature=request.temperature,
            max_tokens=request.max_tokens
        )
        
        return GenerationResponse(
            text=response["message"]["content"],
            model="gemini-2.0-flash",
            total_duration=response.get("total_duration")
        )
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Gemini service error: {str(e)}")


@router.post("/plant-care-advice/{plant_id}")
async def get_plant_care_advice(
    plant_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get AI-generated care advice for a specific plant"""
    try:
        # Get the plant
        plant = db.scalars(
            select(Plant).where(
                Plant.id == plant_id,
                Plant.user_id == current_user.id
            )
        ).first()
        
        if not plant:
            raise HTTPException(status_code=404, detail="Plant not found")
        
        # Create prompt for plant care advice
        system_prompt = """You are a plant care expert. Provide specific, actionable advice for caring for plants based on their information. 
        Focus on practical tips for watering, light, soil, and general care. Keep your advice concise and helpful."""
        
        prompt = f"""Please provide care advice for my plant with the following information:
        
        Plant Name: {plant.name}
        Species: {plant.species or 'Unknown'}
        Care Level: {plant.care_level or 'Unknown'}
        Light Requirements: {plant.light_requirements or 'Unknown'}
        Water Frequency: {plant.water_frequency or 'Unknown'} days
        Current Location: {plant.location or 'Unknown'}
        Last Watered: {plant.last_watered or 'Unknown'}
        Notes: {plant.notes or 'No additional notes'}
        
        Please provide specific care advice including:
        1. Watering schedule and tips
        2. Light requirements and positioning
        3. General health tips
        4. Any specific concerns based on the plant information
        """
        
        response = await gemini_service.generate(
            prompt=prompt,
            system=system_prompt,
            temperature=0.7,
            max_tokens=1000
        )
        
        return {
            "plant_id": plant_id,
            "plant_name": plant.name,
            "advice": response["message"]["content"]
        }
        
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"AI service error: {str(e)}")


@router.post("/plant-identification")
async def identify_plant(
    plant_description: str,
    current_user: User = Depends(get_current_user)
):
    """Identify plant species from description"""
    try:
        system_prompt = """You are a botanist and plant identification expert. 
        Help identify plants based on descriptions. Provide the most likely species, 
        care requirements, and any important information about the plant.
        
        Format your response as JSON with the following structure:
        {
            "likely_species": "Scientific and common names",
            "confidence": "High/Medium/Low",
            "care_level": "Easy/Medium/Hard",
            "light_requirements": "Light requirements",
            "water_frequency": "Watering frequency in days",
            "additional_info": "Any additional care tips or information"
        }
        """
        
        prompt = f"""Please identify this plant based on the following description:
        
        {plant_description}
        
        Provide identification and care information in the specified JSON format."""
        
        response = await gemini_service.generate(
            prompt=prompt,
            system=system_prompt,
            temperature=0.3,  # Lower temperature for more consistent formatting
            max_tokens=800
        )
        
        # Try to parse JSON response
        try:
            response_text = response["message"]["content"]
            # Extract JSON from response if wrapped in code blocks
            if "```json" in response_text:
                json_start = response_text.find("```json") + 7
                json_end = response_text.find("```", json_start)
                json_text = response_text[json_start:json_end].strip()
            else:
                json_text = response_text
                
            plant_info = json.loads(json_text)
            return plant_info
            
        except json.JSONDecodeError:
            # If JSON parsing fails, return raw response
            return {
                "raw_response": response["message"]["content"],
                "error": "Could not parse structured response"
            }
            
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"AI service error: {str(e)}")


@router.post("/plant-health-check/{plant_id}")
async def check_plant_health(
    plant_id: int,
    symptoms: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get AI diagnosis for plant health issues"""
    try:
        # Get the plant
        plant = db.scalars(
            select(Plant).where(
                Plant.id == plant_id,
                Plant.user_id == current_user.id
            )
        ).first()
        
        if not plant:
            raise HTTPException(status_code=404, detail="Plant not found")
        
        system_prompt = """You are a plant health expert. Diagnose plant problems based on symptoms 
        and provide treatment recommendations. Focus on common issues like pests, diseases, 
        watering problems, and environmental stress."""
        
        prompt = f"""Please diagnose health issues for my plant based on these symptoms:
        
        Plant Information:
        - Name: {plant.name}
        - Species: {plant.species or 'Unknown'}
        - Care Level: {plant.care_level or 'Unknown'}
        - Light Requirements: {plant.light_requirements or 'Unknown'}
        - Last Watered: {plant.last_watered or 'Unknown'}
        - Location: {plant.location or 'Unknown'}
        
        Symptoms:
        {symptoms}
        
        Please provide:
        1. Likely diagnosis
        2. Immediate treatment steps
        3. Prevention advice
        4. When to seek professional help (if serious)
        """
        
        response = await gemini_service.generate(
            prompt=prompt,
            system=system_prompt,
            temperature=0.5,
            max_tokens=1000
        )
        
        return {
            "plant_id": plant_id,
            "plant_name": plant.name,
            "symptoms": symptoms,
            "diagnosis": response["message"]["content"]
        }
        
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"AI service error: {str(e)}")


@router.post("/watering-reminder/{plant_id}")
async def get_watering_reminder(
    plant_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get personalized watering reminder for a plant"""
    try:
        # Get the plant
        plant = db.scalars(
            select(Plant).where(
                Plant.id == plant_id,
                Plant.user_id == current_user.id
            )
        ).first()
        
        if not plant:
            raise HTTPException(status_code=404, detail="Plant not found")
        
        system_prompt = """You are a plant care assistant. Provide personalized watering reminders 
        and tips based on plant information and watering history. Be encouraging and helpful."""
        
        prompt = f"""Create a watering reminder for my plant:
        
        Plant: {plant.name}
        Species: {plant.species or 'Unknown'}
        Water Frequency: {plant.water_frequency or 'Unknown'} days
        Last Watered: {plant.last_watered or 'Never recorded'}
        Location: {plant.location or 'Unknown'}
        Care Level: {plant.care_level or 'Unknown'}
        Notes: {plant.notes or 'No notes'}
        
        Please provide:
        1. Is watering needed now?
        2. Specific watering tips for this plant
        3. Signs to watch for
        4. Next watering schedule
        """
        
        response = await gemini_service.generate(
            prompt=prompt,
            system=system_prompt,
            temperature=0.6,
            max_tokens=600
        )
        
        return {
            "plant_id": plant_id,
            "plant_name": plant.name,
            "reminder": response["message"]["content"]
        }
        
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"AI service error: {str(e)}")  
