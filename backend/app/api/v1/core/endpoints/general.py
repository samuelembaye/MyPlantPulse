from app.api.v1.core.models import (
    User,
    Plant,
    Token,
    SensorReading,
)
from app.api.v1.core.schemas import (
    UserRegisterSchema,
    UserRegisterRequest,
    TokenSchema,
    UserUpdate,
    UserOutSchema,
    PasswordChangeRequest,
    PlantCreate,
    PlantUpdate,
    PlantResponse,
    WaterPlantRequest,
    SensorDataRequest,
    SensorDataResponse,
    TriggerWateringRequest,
)
from app.db_setup import get_db
from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select, delete
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session
from typing import Annotated, List
import requests
from pydantic import ValidationError
from app.security import hash_password, verify_password, create_database_token, get_current_token, get_current_user
from datetime import datetime

router = APIRouter(tags=["general"], prefix="/api")


@router.get("/users", response_model=list[UserOutSchema])
def list_users(db: Session = Depends(get_db)):
    """List all users"""
    users = db.scalars(select(User)).all()
    return users


@router.get("/users/{user_id}", response_model=UserOutSchema)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """Get detailed user information"""
    user = db.scalars(select(User).where(User.id == user_id)).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


# Plant endpoints
@router.post("/plants", response_model=PlantResponse, status_code=status.HTTP_201_CREATED)
def create_plant(
    plant: PlantCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add a new plant to user's collection"""
    db_plant = Plant(
        **plant.model_dump(),
        user_id=current_user.id
    )
    db.add(db_plant)
    db.commit()
    db.refresh(db_plant)
    return db_plant


@router.get("/plants", response_model=List[PlantResponse])
def get_user_plants(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all plants for current user"""
    plants = db.scalars(
        select(Plant).where(Plant.user_id == current_user.id)
    ).all()
    return plants


@router.get("/plants/{plant_id}", response_model=PlantResponse)
def get_plant(
    plant_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get specific plant details"""
    plant = db.scalars(
        select(Plant).where(
            Plant.id == plant_id,
            Plant.user_id == current_user.id
        )
    ).first()
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    return plant


@router.put("/plants/{plant_id}", response_model=PlantResponse)
def update_plant(
    plant_id: int,
    plant_update: PlantUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update plant information"""
    plant = db.scalars(
        select(Plant).where(
            Plant.id == plant_id,
            Plant.user_id == current_user.id
        )
    ).first()
    
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    # Update only non-None fields
    update_data = plant_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(plant, field, value)
    
    db.commit()
    db.refresh(plant)
    return plant


@router.delete("/plants/{plant_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_plant(
    plant_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Remove plant from collection"""
    plant = db.scalars(
        select(Plant).where(
            Plant.id == plant_id,
            Plant.user_id == current_user.id
        )
    ).first()
    
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    db.delete(plant)
    db.commit()


@router.post("/plants/{plant_id}/water", response_model=PlantResponse)
def water_plant(
    plant_id: int,
    water_request: WaterPlantRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Record watering a plant"""
    plant = db.scalars(
        select(Plant).where(
            Plant.id == plant_id,
            Plant.user_id == current_user.id
        )
    ).first()
    
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    # Set watered time to now if not provided
    watered_at = water_request.watered_at or datetime.utcnow()
    plant.last_watered = watered_at
    
    db.commit()
    db.refresh(plant)
    return plant


# User management endpoints
@router.post("/user", status_code=status.HTTP_201_CREATED)
def register_user(
    user: UserRegisterRequest, db: Session = Depends(get_db)
) -> UserOutSchema:
    """Register a new user"""
    existing_user = db.scalars(select(User).where(User.email == user.email)).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    try:
        # Hash the password before storing
        user_data = user.model_dump()
        user_data['password_hash'] = hash_password(user_data.pop('password'))
        
        db_user = User(**user_data)
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User registration failed"
        )


@router.post("/token")
def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Session = Depends(get_db),
) -> TokenSchema:
    """User login"""
    user = db.scalars(select(User).where(User.email == form_data.username)).first()
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if user.disabled:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account disabled",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    try:
        # Create token
        token = create_database_token(user_id=user.id, db=db)
        return TokenSchema(
            access_token=token.token,
            token_type="bearer",
            user_id=user.id,
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Token creation failed"
        )


@router.delete("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    current_token: Token = Depends(get_current_token),
    db: Session = Depends(get_db),
):
    """User logout"""
    db.delete(current_token)
    db.commit()


@router.post("/user/change-password", status_code=status.HTTP_200_OK)
def change_password(
    password_data: PasswordChangeRequest,
    db: Session = Depends(get_db)
):
    """Change user password"""
    user = db.scalars(select(User).where(User.id == password_data.user_id)).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    if not verify_password(password_data.current_password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Current password is incorrect"
        )
    
    try:
        user.password_hash = hash_password(password_data.new_password)
        db.commit()
        return {"message": "Password changed successfully"}
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Password change failed"
        )


# Sensor Data Endpoints
@router.post("/sensor-data", response_model=dict)
def receive_sensor_data(
    sensor_data: SensorDataRequest,
    db: Session = Depends(get_db)
):
    """Receive sensor data from embedded device"""
    try:
        # Set timestamp if not provided
        timestamp = sensor_data.timestamp or datetime.utcnow()
        
        # Find associated plant by device_id
        plant = db.scalars(
            select(Plant).where(Plant.device_id == sensor_data.device_id)
        ).first()
        
        # Create sensor reading record
        sensor_reading = SensorReading(
            device_id=sensor_data.device_id,
            temperature=sensor_data.temperature,
            humidity=sensor_data.humidity,
            soil_moisture=sensor_data.soil_moisture,
            battery_level=sensor_data.battery_level,
            timestamp=timestamp,
            plant_id=plant.id if plant else None
        )
        
        db.add(sensor_reading)
        
        # Update plant's last sensor reading timestamp if plant exists
        if plant:
            plant.last_sensor_reading = timestamp
            
            # Auto-trigger watering if soil moisture is too low (optional logic)
            if (sensor_data.soil_moisture is not None and 
                sensor_data.soil_moisture < 20.0 and  # Below 20% moisture
                plant.water_frequency is not None):
                
                # Check if enough time has passed since last watering
                if (plant.last_watered is None or 
                    (datetime.utcnow() - plant.last_watered).days >= plant.water_frequency):
                    
                    # Log that auto-watering would be triggered
                    # (Actual triggering would happen in a separate endpoint)
                    print(f"AUTO-WATER TRIGGER: Plant {plant.name} needs watering (moisture: {sensor_data.soil_moisture}%)")
        
        db.commit()
        
        return {
            "status": "success",
            "message": "Sensor data received",
            "device_id": sensor_data.device_id,
            "plant_associated": plant is not None,
            "timestamp": timestamp
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to store sensor data: {str(e)}"
        )


@router.get("/plants/{plant_id}/sensor-data", response_model=List[SensorDataResponse])
def get_plant_sensor_data(
    plant_id: int,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get latest sensor readings for a plant"""
    # Verify plant ownership
    plant = db.scalars(
        select(Plant).where(
            Plant.id == plant_id,
            Plant.user_id == current_user.id
        )
    ).first()
    
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    if not plant.device_id:
        raise HTTPException(status_code=400, detail="Plant has no associated sensor device")
    
    # Get recent sensor readings
    sensor_readings = db.scalars(
        select(SensorReading)
        .where(SensorReading.device_id == plant.device_id)
        .order_by(SensorReading.timestamp.desc())
        .limit(limit)
    ).all()
    
    return sensor_readings


@router.post("/plants/{plant_id}/trigger-watering")
def trigger_plant_watering(
    plant_id: int,
    watering_request: TriggerWateringRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Trigger automatic watering for a plant via its sensor device"""
    # Verify plant ownership
    plant = db.scalars(
        select(Plant).where(
            Plant.id == plant_id,
            Plant.user_id == current_user.id
        )
    ).first()
    
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    if not plant.device_id:
        raise HTTPException(status_code=400, detail="Plant has no associated sensor device")
    
    try:
        # TODO: Replace with actual sensor device IP discovery
        # For now, use a placeholder IP - you'll need to implement device discovery
        sensor_ip = "192.168.1.100"  # This should be dynamically discovered
        
        # Send HTTP request to sensor device to trigger pump
        response = requests.post(
            f"http://{sensor_ip}/trigger-pump",
            json={"duration": watering_request.duration_seconds},
            timeout=10
        )
        
        if response.status_code == 200:
            # Update last_watered timestamp
            plant.last_watered = datetime.utcnow()
            db.commit()
            
            return {
                "status": "success", 
                "message": f"Watering triggered for {watering_request.duration_seconds} seconds",
                "plant_name": plant.name,
                "device_id": plant.device_id
            }
        else:
            raise HTTPException(
                status_code=500, 
                detail=f"Sensor device responded with status {response.status_code}"
            )
            
    except requests.RequestException as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to communicate with sensor device: {str(e)}"
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to trigger watering: {str(e)}"
        )


@router.get("/sensor-devices", response_model=List[dict])
def list_sensor_devices(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all sensor devices and their associated plants"""
    # Get all plants for the user with device_id
    plants_with_sensors = db.scalars(
        select(Plant).where(
            Plant.user_id == current_user.id,
            Plant.device_id.isnot(None)
        )
    ).all()
    
    # Get recent sensor readings for each device
    devices = []
    for plant in plants_with_sensors:
        latest_reading = db.scalars(
            select(SensorReading)
            .where(SensorReading.device_id == plant.device_id)
            .order_by(SensorReading.timestamp.desc())
            .limit(1)
        ).first()
        
        devices.append({
            "device_id": plant.device_id,
            "plant_id": plant.id,
            "plant_name": plant.name,
            "last_reading": latest_reading.timestamp if latest_reading else None,
            "latest_data": {
                "temperature": latest_reading.temperature if latest_reading else None,
                "humidity": latest_reading.humidity if latest_reading else None,
                "soil_moisture": latest_reading.soil_moisture if latest_reading else None,
                "battery_level": latest_reading.battery_level if latest_reading else None,
            } if latest_reading else None
        })
    
    return devices

