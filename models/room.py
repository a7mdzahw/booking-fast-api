from db import Base
from pydantic import BaseModel
from typing import TYPE_CHECKING
from sqlmodel import Field, Relationship

if TYPE_CHECKING:
    from models.reservation import Reservation


class Room(Base, table=True):
    __tablename__ = "rooms"
    id: int = Field(default=None, primary_key=True)
    name: str = Field(nullable=False)
    capacity: int = Field(nullable=False)
    is_available: bool = Field(default=True)
    reservations: list["Reservation"] = Relationship(back_populates="room")


class RoomResponse(BaseModel):
    id: int
    name: str
    capacity: int
    is_available: bool

    class Config:
        from_attributes = True


class RoomCreate(BaseModel):
    name: str
    capacity: int
