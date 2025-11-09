from db import Base
from sqlalchemy import Column, Integer, Date, ForeignKey
from sqlalchemy.orm import relationship
from pydantic import BaseModel
from datetime import date


class Reservation(Base):
    __tablename__ = "reservations"

    id = Column(Integer, primary_key=True)
    room_id = Column(Integer, ForeignKey("rooms.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)

    # relationships
    room = relationship("Room", back_populates="reservations")
    user = relationship("User", back_populates="reservations")


class ReservationResponse(BaseModel):
    id: int
    room_name: str
    username: str
    start_date: date
    end_date: date

    class Config:
        from_attributes = True


class ReservationCreate(BaseModel):
    room_id: int
    start_date: date
    end_date: date
