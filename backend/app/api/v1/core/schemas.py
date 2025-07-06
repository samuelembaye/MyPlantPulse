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


class ExerciseTypeBase(BaseModel):
    id: int
    name: str
    
    model_config = ConfigDict(from_attributes=True)

class UserProfileBase(BaseModel):
    user_id: int = Field(..., description="User ID")
    liked_exercise_types: Optional[List[ExerciseTypeBase]] = Field(default=None, description="User's preferred exercise types")
    disliked_exercise_types: Optional[List[ExerciseTypeBase]] = Field(default=None, description="User's disliked exercise types")
    obstacles: Optional[str] = Field(default=None, description="User's physical limitations or obstacles")
    goals: Optional[str] = Field(default=None, description="User's fitness goals")
    age: Optional[int] = Field(default=None, description="User's age")
    height: Optional[int] = Field(default=None, description="User's height in centimeters")
    weight: Optional[int] = Field(default=None, description="User's weight in kilograms")
    gender_id: Optional[int] = Field(default=None, description="Gender ID")
    equipment: Optional[str] = Field(default=None, description="User's available equipment")
    level: Optional[str] = Field(default=None, description="User's fitness level")
    duration: Optional[int] = Field(default=None, description="User's preferred workout duration in minutes")
    frequency: Optional[int] = Field(default=None, description="User's preffered workout frequency per week")
    
    model_config = ConfigDict(from_attributes=True)


class SourceBase(BaseModel):
    name: str = Field(..., description="Source name")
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



class CreateCustomExercise(BaseModel):
    title: str = Field(..., min_length=1, max_length=255, description="Exercise title")
    type: str | None = Field(..., max_length=100, description="Type of exercise")
    body_part: str | None = Field(..., max_length=100, description="Target body part")
    equipment: str | None = Field(..., max_length=100, description="Required equipment")
    description: str | None = Field(..., description="Exercise description")
    baseline_reps: int | None = Field(..., description="Baseline reps")
    baseline_sets: int | None = Field(..., description="Baseline sets")
    baseline_weight: int | None = Field(..., description="Baseline weight")
    source_id: int = Field(..., description="Source ID")
    created_by_user_id: int | None = Field(..., description="User ID of the creator")
    baseline_duration: int | None = Field(..., description="Baseline duration")
    baseline_distance: int | None = Field(..., description="Baseline distance")
    instructions: str | None = Field(..., description="Instructions for the exercise")
    model_config = ConfigDict(from_attributes=True)



class ExerciseTypeIds(BaseModel):
    exercise_type_ids: List[int] = Field(..., description="List of exercise type IDs")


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

class UserProfileUpdate(BaseModel):
    obstacles: str | None = None
    goals: str | None = None
    age: int | None = None
    height: int | None = None
    weight: int | None = None
    obstacles: str | None = None
    goals: str | None = None
    gender_id: int | None = None
    equipment: str | None = None
    level: str | None = None
    duration: int | None = None
    frequency: int | None = None
    model_config = ConfigDict(from_attributes=True)

class ExerciseUpdate(BaseModel):
    title: str | None = None
    type: str | None = None
    body_part: str | None = None
    equipment: str | None = None
    level: str | None = None
    description: str | None = None
    main_muscle: str | None = None
    secondary_muscles: str | None = None
    baseline_reps: int | None = None
    baseline_sets: int | None = None
    baseline_weight: int | None = None
    baseline_duration: int | None = None
    baseline_distance: int | None = None
    instructions: str | None = None
    model_config = ConfigDict(from_attributes=True)

class WorkoutBase(BaseModel):
    name: str = Field(..., description="Workout name")
    model_config = ConfigDict(from_attributes=True)





class GenerationRequest(BaseModel):
    prompt: str
    model: str = "llama3"
    options: Optional[dict] = None
    stream: bool = False

class GenerationResponse(BaseModel):
    text: str
    model: str
    total_duration: Optional[float] = None

class ExerciseResponse(BaseModel):
    id: int
    title: str
    type: Optional[str] = None
    body_part: Optional[str] = None
    equipment: Optional[str] = None
    level: Optional[str] = None
    description: Optional[str] = None
    main_muscle: Optional[str] = None
    secondary_muscles: Optional[str] = None
    baseline_reps: Optional[int] = None
    baseline_sets: Optional[int] = None
    baseline_weight: Optional[int] = None
    baseline_duration: Optional[int] = None
    baseline_distance: Optional[int] = None
    instructions: Optional[str] = None
    source_id: Optional[int] = None
    source_name: Optional[str] = None
    
    class Config:
        orm_mode = True

class PaginatedExerciseResponse(BaseModel):
    items: List[ExerciseResponse]
    total: int
    page: int
    page_size: int
    total_pages: int

class FilterOptions(BaseModel):
    types: List[str]
    body_parts: List[str]
    equipment: List[str]
    levels: List[str]
    main_muscles: List[str]


class WorkoutExerciseUpdate(BaseModel):
    sets: Optional[int] = None
    reps: Optional[int] = None
    weight: Optional[float] = None
    duration: Optional[int] = None
    distance: Optional[float] = None
    notes: Optional[str] = None
    completed: Optional[bool] = None

class ExercisePerformanceBase(BaseModel):
    exercise_id: int
    workout_id: int
    user_id: int
    sets: Optional[int] = None
    reps: Optional[int] = None
    weight: Optional[int] = None
    duration: Optional[int] = None
    distance: Optional[int] = None
    notes: Optional[str] = None
    performed_at: datetime

    model_config = ConfigDict(from_attributes=True)

class ExercisePerformanceCreate(ExercisePerformanceBase):
    pass

class ExercisePerformanceRead(ExercisePerformanceBase):
    id: int

# Add the missing PasswordChangeRequest schema
class PasswordChangeRequest(BaseModel):
    user_id: int
    current_password: str
    new_password: str
    model_config = ConfigDict(from_attributes=True)