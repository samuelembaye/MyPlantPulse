from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from typing import Optional, Dict, Any, List
from app.api.v1.ai.services import OllamaService
from app.api.v1.ai.ai_schemas import GenerationRequest, GenerationResponse
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.api.v1.core.models import User, Exercise, UserProfile, ExerciseType
from app.api.v1.core.schemas import ExerciseComplete
from app.db_setup import get_db
from app.api.v1.ai.utils import validate_column_values_ai_generated, validate_column_values_ai_tailored
import asyncio
import json
import re
router = APIRouter(tags=["ai"], prefix="/ai")

# Initialize the Ollama service
ollama_service = OllamaService()


def extract_json_from_response(response_text: str) -> dict:
    print(f"Attempting to extract JSON from: {response_text[:100]}...")  # Print first 100 chars
    
    # First try to find JSON in code blocks
    json_pattern = r'```(?:json|JSON)?\s*([\s\S]*?)```'
    matches = re.findall(json_pattern, response_text)
    
    if matches:
        # Try each match until we find valid JSON
        for match in matches:
            try:
                json_str = match.strip()
                print(f"Trying to parse JSON: {json_str[:50]}...")  # First 50 chars
                return json.loads(json_str)
            except json.JSONDecodeError as e:
                print(f"JSON parse error: {e}")
                continue
    
    # If no JSON in code blocks, try to find JSON-like structure with braces
    try:
        # Look for content between braces
        brace_pattern = r'\{[\s\S]*\}'
        brace_matches = re.findall(brace_pattern, response_text)
        
        if brace_matches:
            for brace_match in brace_matches:
                try:
                    return json.loads(brace_match)
                except json.JSONDecodeError:
                    continue
    except Exception as e:
        print(f"Error in brace matching: {e}")
    
    # If all else fails, try to parse the entire response
    try:
        return json.loads(response_text)
    except json.JSONDecodeError:
        print("Failed to parse JSON from any part of the response")
        return None


@router.get("/models")
async def list_models():
    """List available models in Ollama"""
    try:
        models = await ollama_service.list_models()
        return {"models": models}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Ollama service error: {str(e)}")

@router.post("/generate", response_model=GenerationResponse)
async def generate_text(request: GenerationRequest):
    """Generate text using Ollama model"""
    try:
        if request.stream:
            return await stream_response(request)
        
        response = await ollama_service.generate(
            model=request.model,
            prompt=request.prompt,
            system=request.system,
            temperature=request.temperature,
            max_tokens=request.max_tokens
        )
        
        return GenerationResponse(
            text=response["message"]["content"],
            model=request.model,
            total_duration=response.get("total_duration")
        )
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Ollama service error: {str(e)}")

async def stream_response(request: GenerationRequest):
    """Handle streaming responses"""
    try:
        stream = await ollama_service.generate(
            model=request.model,
            prompt=request.prompt,
            system=request.system,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
            stream=True
        )
        
        async def response_generator():
            try:
                for chunk in stream:
                    if "message" in chunk and "content" in chunk["message"]:
                        yield chunk["message"]["content"]
            except Exception as e:
                yield f"Error: {str(e)}"
        
        return StreamingResponse(
            response_generator(),
            media_type="text/plain"
        )
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Streaming error: {str(e)}")

@router.post("/ai_tailored_exercise/{user_id}/{exercise_id}", response_model=ExerciseComplete)
async def ai_tailored_exercise(user_id: int, exercise_id: int, db: Session = Depends(get_db)):
    """Generate adapted exercise using Ollama model"""
    try:
        user_profile = db.scalars(select(UserProfile).where(UserProfile.user_id == user_id)).first()
        exercise = db.scalars(select(Exercise).where(Exercise.id == exercise_id)).first()
        system_prompt = """Generate an adapted version of this workout exercise for the my preferences. The exercise should be adapted to the my needs and preferences but still be the same exercise and similar enought to the original exercise. 
        You must output the changed exercise in this JSON format: 
        ```json 
            {'changed_instructions': 'the changed step by step instructions based on the on the original exercise and the users preferences and needs',
             'reasoning': 'reasoning for the changes'} 
        ```
        """ 
        prompt = f"""Here is some context for the exercise and the user to adapt the exercise to:
        The orignal exercise title is: {exercise.title}
        The original description of the exercise is: {exercise.description}
        The types of exercises I like are: {user_profile.liked_exercise_types}
        The types of exercises I dislike are: {user_profile.disliked_exercise_types}
        My overall fitness level is: {user_profile.level}
        My Notes and goals are: {user_profile.goals}
        My limitations are: {user_profile.obstacles}
        """


        response = await ollama_service.generate(
            model="deepseek-r1:7b",
            prompt=prompt,
            system=system_prompt,
            temperature=0.7,
            max_tokens=1000,
            stream=False
        )

        # Handle the response format
        if hasattr(response, 'message') and hasattr(response.message, 'content'):
            result_text = response.message.content
        elif isinstance(response, dict) and "message" in response and "content" in response["message"]:
            result_text = response["message"]["content"]
        else:
            print(f"Unexpected response format: {response}")
            raise HTTPException(status_code=503, detail="Unexpected AI response format")

        ai_tailored_exercise_response = extract_json_from_response(result_text)
        print("Parsed JSON response:", ai_tailored_exercise_response)

        if ai_tailored_exercise_response is None:
            raise HTTPException(status_code=400, detail="Error parsing JSON in tailored exercise response")
        
        try:
            validated_exercise = validate_column_values_ai_tailored(ai_tailored_exercise_response)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        
        adapted_exercise = Exercise(
            title=f"{exercise.title} Tailored for you",
            type=exercise.type,
            body_part=exercise.body_part,
            equipment=exercise.equipment,
            level=exercise.level,
            description=exercise.description,
            main_muscle=exercise.main_muscle,
            secondary_muscles=exercise.secondary_muscles,
            baseline_reps=exercise.baseline_reps,
            baseline_sets=exercise.baseline_sets,
            baseline_weight=exercise.baseline_weight,
            baseline_duration=exercise.baseline_duration,
            baseline_distance=exercise.baseline_distance,
            instructions=validated_exercise["changed_instructions"],
            reasoning=validated_exercise["reasoning"],
            source_id=2,
            created_by_user_id=user_id,
            based_on_exercise_id=exercise_id
        )

        db.add(adapted_exercise)
        db.commit()
        db.refresh(adapted_exercise)


        return adapted_exercise
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Ollama service error: {str(e)}")  

@router.post("/ai_generated_exercise/{user_id}", response_model=ExerciseComplete)
async def ai_generated_exercise(user_id: int, db: Session = Depends(get_db)):
    """Generate an entirely new exercise using Ollama model"""
    try:
        user_profile = db.scalars(select(UserProfile).where(UserProfile.user_id == user_id)).first()
        types = db.scalars(select(ExerciseType)).all()
        system_prompt = """Generate a workout exercise based on my preferences. The exercise should be adapted to my needs and preferences. 
        You must output the exercise in this JSON format: 
        ```json 
            {
                'title': 'The title of the exercise',
                'type' : 'The type of exercise, choose between the existing types which are: {types}'
                'body_part': 'Which body part is the main subject of the exercise,only one'
                'equipment': 'if this exercise requires any equipment, output it here, otherwise leave blank'
                'level': 'what is the overall fitness level required for this exercise'
                'description': 'A short description of the exercise, around 3 sentences'
                'main_muscle': 'which muscle is used most'
                'baseline_reps': 'amount of reps that makes sense for a beginner a single number (unless the exercise is cardio)'
                'baseline_sets': 'amount of sets that makes sense for a beginner a single number (unless the exercise is cardio)'
                'baseline_weight': 'amount of weight that makes sense for a beginner a single number (unless the exercise is cardio)'
                'baseline_duration': 'amount of time that makes sense for a beginner a single number in seconds without any units (if the exercise is cardio)'
                'baseline_distance': 'amount of distance that makes sense for a beginner a single number in meters without any units (if the exercise is cardio)'
                'instructions': 'step by step instructions for the exercise'
                'reasoning': 'reasoning for why this exercise was chosen for the user'
            }
        ```
        """ 
        prompt = f"""Here is some context for the exercise:
        My fitness goals are: {user_profile.goals}
        My limitations are: {user_profile.obstacles}
        The types of exercises I like are: {user_profile.liked_exercise_types}
        The types of exercises I dislike are: {user_profile.disliked_exercise_types}
        My overall fitness level is: {user_profile.level}
        My Notes and goals are: {user_profile.goals}
        My limitations are: {user_profile.obstacles}
        """

        response = await ollama_service.generate(
            model="deepseek-r1:7b",
            prompt=prompt,
            system=system_prompt,
            temperature=0.7,
            max_tokens=2000,
            stream=False
        )

        # Handle the response format
        if hasattr(response, 'message') and hasattr(response.message, 'content'):
            result_text = response.message.content
        elif isinstance(response, dict) and "message" in response and "content" in response["message"]:
            result_text = response["message"]["content"]
        else:
            print(f"Unexpected response format: {response}")
            raise HTTPException(status_code=503, detail="Unexpected AI response format")

        ai_generated_exercise_response = extract_json_from_response(result_text)
        print(ai_generated_exercise_response)

        if ai_generated_exercise_response is None:
            raise HTTPException(status_code=400, detail="Error parsing JSON in tailored exercise response")
        
        try:
            validated_exercise = validate_column_values_ai_generated(ai_generated_exercise_response)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

        
        generated_exercise = Exercise(
            title=validated_exercise["title"],
            type=validated_exercise["type"],
            body_part=validated_exercise["body_part"],
            equipment=validated_exercise["equipment"],
            level=validated_exercise["level"],
            description=validated_exercise["description"],
            main_muscle=validated_exercise["main_muscle"],
            secondary_muscles=validated_exercise["secondary_muscles"],
            baseline_reps=validated_exercise["baseline_reps"],
            baseline_sets=validated_exercise["baseline_sets"],
            baseline_weight=validated_exercise["baseline_weight"],
            baseline_duration=validated_exercise["baseline_duration"],
            baseline_distance=validated_exercise["baseline_distance"],
            instructions=validated_exercise["instructions"],
            reasoning=validated_exercise["reasoning"],
            source_id=3,
            created_by_user_id=user_id,
            based_on_exercise_id=None
        )

        db.add(generated_exercise)
        db.commit()
        db.refresh(generated_exercise)


        return generated_exercise
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Ollama service error: {str(e)}")  
