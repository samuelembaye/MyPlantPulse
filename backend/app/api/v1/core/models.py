from sqlalchemy import Column, ForeignKey, Integer, String, Table, Text, DateTime, Boolean, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from typing import List
from datetime import datetime


#TODO remove nullable=True for mandatory fields before production


class Base(DeclarativeBase):
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)


plant_user_association = Table(
    "plant_user_association",
    Base.metadata,
    Column("workout_id", ForeignKey("workouts.id"), primary_key=True),
    Column("exercise_id", ForeignKey("exercises.id"), primary_key=True)
)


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
    plants: Mapped[List["Plant"]] = relationship(
        "Plant",
        secondary=plant_user_association,
        back_populates="users_saved"
    )

    tokens: Mapped[List["Token"]] = relationship(back_populates="user")

    created_plants: Mapped[List["Plant"]] = relationship(back_populates="created_by_user")


    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    def __repr__(self) -> str:
        return f"<User {self.email} ({self.full_name})>"

class Plant(Base):
    __tablename__ = "exercises"

    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    type: Mapped[str] = mapped_column(String(100), nullable=True)
    moisture_status: Mapped[str] = mapped_column(String(100), nullable=True)
    temperature: Mapped[str] = mapped_column(String(100), nullable=True)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(),
        onupdate=func.now()
    )
    last_watered: Mapped[datetime] = mapped_column(
    server_default=func.now(),
    onupdate=func.now()
    )

    # Relationships
    users_saved: Mapped[List["User"]] = relationship(
        "User",
        secondary=plant_user_association,
        back_populates="plants"
    )

    created_by_user: Mapped["User"] = relationship(back_populates="created_plants")


    def __repr__(self) -> str:
        return f"<Exercise {self.title}>"




