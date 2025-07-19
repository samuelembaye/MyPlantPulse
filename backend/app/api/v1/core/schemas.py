from datetime import datetime
from typing import List, Optional  # Add this import
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserRegisterRequest(BaseModel):
    """Schema for user registration with plain password"""
    email: EmailStr
    first_name: str
    last_name: str
    password: str = Field(..., min_length=8, description="User password")
    model_config = ConfigDict(from_attributes=True)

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


# Plant Schemas
class PlantCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="Plant name")
    species: str | None = Field(None, max_length=255, description="Plant species")
    care_level: str | None = Field(None, max_length=50, description="Care difficulty level")
    light_requirements: str | None = Field(None, max_length=100, description="Light requirements")
    water_frequency: int | None = Field(None, description="Days between watering")
    notes: str | None = Field(None, description="Additional notes about the plant")
    location: str | None = Field(None, max_length=255, description="Location of the plant")
    model_config = ConfigDict(from_attributes=True)

class PlantUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255, description="Plant name")
    species: str | None = Field(None, max_length=255, description="Plant species")
    care_level: str | None = Field(None, max_length=50, description="Care difficulty level")
    light_requirements: str | None = Field(None, max_length=100, description="Light requirements")
    water_frequency: int | None = Field(None, description="Days between watering")
    notes: str | None = Field(None, description="Additional notes about the plant")
    location: str | None = Field(None, max_length=255, description="Location of the plant")
    last_watered: datetime | None = Field(None, description="Last watered timestamp")
    model_config = ConfigDict(from_attributes=True)

class PlantResponse(BaseModel):
    id: int
    name: str
    species: str | None
    care_level: str | None
    light_requirements: str | None
    water_frequency: int | None
    notes: str | None
    location: str | None
    created_at: datetime
    updated_at: datetime
    last_watered: datetime | None
    user_id: int
    model_config = ConfigDict(from_attributes=True)

class WaterPlantRequest(BaseModel):
    watered_at: datetime | None = Field(None, description="When the plant was watered (defaults to now)")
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


# Add the missing PasswordChangeRequest schema
class PasswordChangeRequest(BaseModel):
    user_id: int
    current_password: str
    new_password: str
    model_config = ConfigDict(from_attributes=True)