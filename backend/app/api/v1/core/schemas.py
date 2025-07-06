from datetime import datetime
from typing import List, Optional  # Add this import
from pydantic import BaseModel, ConfigDict, EmailStr, Field



class UserRegisterSchema(BaseModel):
    email: EmailStr
    first_name: str
    last_name: str
    password_hash: str = Field(..., description="Hashed password for the user")
    model_config = ConfigDict(from_attributes=True)

class UserOutSchema(BaseModel):
    id: int
    email: EmailStr
    first_name: str
    last_name: str
    model_config = ConfigDict(from_attributes=True)





#TODO: Make not nullable

class ExerciseComplete(BaseModel):
    id: int = Field(..., description="Exercise ID")
    title: str = Field(..., min_length=1, max_length=255, description="Exercise title")
    type: str | None = Field(..., max_length=100, description="Type of exercise")
    body_part: str | None = Field(..., max_length=100, description="Target body part")
    equipment: str | None = Field(..., max_length=100, description="Required equipment")
    level: str | None = Field(..., max_length=50, description="Difficulty level")
    description: str | None = Field(..., description="Exercise description")
    main_muscle: str | None = Field(..., max_length=100, description="Main muscle group")
    secondary_muscles: str | None = Field(..., max_length=100, description="Secondary muscle group")
    baseline_reps: int | None = Field(..., description="Baseline reps")
    baseline_sets: int | None = Field(..., description="Baseline sets")
    baseline_weight: int | None = Field(..., description="Baseline weight")
    source_id: int = Field(..., description="Source ID")
    created_by_user_id: int | None = Field(..., description="User ID of the creator")
    based_on_exercise_id: int | None = Field(..., description="Exercise ID of the base exercise")
    baseline_duration: int | None = Field(..., description="Baseline duration")
    baseline_distance: int | None = Field(..., description="Baseline distance")
    instructions: str | None = Field(..., description="Instructions for the exercise")
    reasoning: str | None = Field(..., description="Reasoning for the exercise")
    model_config = ConfigDict(from_attributes=True)








class TokenSchema(BaseModel):
    access_token: str
    token_type: str
    user_id: int

# Update schemas
class UserUpdate(BaseModel):
    email: EmailStr | None = None
    first_name: str | None = None
    last_name: str | None = None
    password_hash: str | None = None
    model_config = ConfigDict(from_attributes=True)



    class Config:
        orm_mode = True



# Add the missing PasswordChangeRequest schema
class PasswordChangeRequest(BaseModel):
    user_id: int
    current_password: str
    new_password: str
    model_config = ConfigDict(from_attributes=True)