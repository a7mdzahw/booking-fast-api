from db import Base
from pydantic import BaseModel
from datetime import datetime, date
from typing import TYPE_CHECKING, Optional
from enum import Enum
from sqlmodel import Field, Relationship

if TYPE_CHECKING:
    from models.room import Room
    from models.user import User


class ReservationStatus(str, Enum):
    CONFIRMED = "confirmed"
    PENDING = "pending"
    CANCELLED = "cancelled"


class Reservation(Base, table=True):
    __tablename__ = "reservations"
    id: int = Field(default=None, primary_key=True)
    room_id: int = Field(nullable=False, foreign_key="rooms.id")
    user_id: int = Field(nullable=False, foreign_key="users.id")
    start_date: datetime = Field(nullable=False)
    end_date: datetime = Field(nullable=False)
    status: ReservationStatus = Field(default=ReservationStatus.PENDING)

    room: "Room" = Relationship(back_populates="reservations")
    user: "User" = Relationship(back_populates="reservations")


class ReservationResponse(BaseModel):
    id: int
    room_name: str
    username: str
    start_date: datetime
    end_date: datetime
    status: ReservationStatus

    class Config:
        from_attributes = True


class GetReservation(ReservationResponse):
    room_id: int
    day: date


class ReservationCreate(BaseModel):
    room_id: int
    start_date: datetime
    end_date: datetime
    status: Optional[ReservationStatus] = ReservationStatus.PENDING


class CancelReservation(BaseModel):
    reservation_id: int


class UpdateReservationStatus(BaseModel):
    status: ReservationStatus


class AvailableSlot(BaseModel):
    id: str
    start: datetime
    end: datetime
    available: Optional[bool] = False
