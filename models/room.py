from db import Base
from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from pydantic import BaseModel


class Room(Base):
    __tablename__ = "rooms"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    capacity = Column(Integer, nullable=False)
    is_available = Column(Boolean, default=True)
    reservations = relationship("Reservation", back_populates="room")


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
