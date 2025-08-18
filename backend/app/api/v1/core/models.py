from sqlalchemy import Column, ForeignKey, Integer, String, Table, Text, DateTime, Boolean, Float, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from typing import List
from datetime import datetime


#TODO remove nullable=True for mandatory fields before production


class Base(DeclarativeBase):
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)


class Token(Base):
    """Token model representing a token"""
    
    __tablename__ = "tokens"
    
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    token: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    user: Mapped["User"] = relationship(back_populates="tokens")

class User(Base):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    first_name: Mapped[str] = mapped_column(String(255), index=True)
    last_name: Mapped[str] = mapped_column(String(255), index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(), onupdate=func.now())
    disabled: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Relationships
    plants: Mapped[List["Plant"]] = relationship(back_populates="owner")
    tokens: Mapped[List["Token"]] = relationship(back_populates="user")

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    def __repr__(self) -> str:
        return f"<User {self.email} ({self.full_name})>"

class Plant(Base):
    __tablename__ = "plants"

    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    species: Mapped[str] = mapped_column(String(255), nullable=True)
    care_level: Mapped[str] = mapped_column(String(50), nullable=True)  # Easy, Medium, Hard
    light_requirements: Mapped[str] = mapped_column(String(100), nullable=True)
    water_frequency: Mapped[int] = mapped_column(nullable=True)  # days between watering
    notes: Mapped[str] = mapped_column(Text, nullable=True)
    location: Mapped[str] = mapped_column(String(255), nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(),
        onupdate=func.now()
    )
    last_watered: Mapped[datetime] = mapped_column(nullable=True)
    
    # Sensor device association
    device_id: Mapped[str] = mapped_column(String(255), nullable=True, index=True)
    last_sensor_reading: Mapped[datetime] = mapped_column(nullable=True)

    # Foreign key to user who owns this plant
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    
    # Relationships
    owner: Mapped["User"] = relationship(back_populates="plants")
    sensor_readings: Mapped[List["SensorReading"]] = relationship(back_populates="plant", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Plant {self.name} ({self.species})>"


class SensorReading(Base):
    __tablename__ = "sensor_readings"

    device_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    temperature: Mapped[float] = mapped_column(Float, nullable=True)
    humidity: Mapped[float] = mapped_column(Float, nullable=True)
    soil_moisture: Mapped[float] = mapped_column(Float, nullable=True)
    battery_level: Mapped[int] = mapped_column(nullable=True)
    timestamp: Mapped[datetime] = mapped_column(server_default=func.now(), index=True)
    
    # Optional: Link to plant
    plant_id: Mapped[int] = mapped_column(ForeignKey("plants.id"), nullable=True)
    
    # Relationships
    plant: Mapped["Plant"] = relationship(back_populates="sensor_readings")

    def __repr__(self) -> str:
        return f"<SensorReading {self.device_id} at {self.timestamp}>"




