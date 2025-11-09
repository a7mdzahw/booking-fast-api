from fastapi import APIRouter, Depends, HTTPException
from db import get_db
from sqlalchemy.orm import Session
from models.room import Room, RoomCreate, RoomResponse

room_router = APIRouter(prefix="/rooms", tags=["rooms"])


@room_router.get("/")
def get_rooms(db: Session = Depends(get_db)) -> list[RoomResponse]:
    rooms = db.query(Room).all()
    return rooms


@room_router.post("/")
def create_room(
    room: RoomCreate,
    db: Session = Depends(get_db),
) -> RoomResponse:
    room = Room(name=room.name, capacity=room.capacity)
    db.add(room)
    db.commit()
    db.refresh(room)
    return room


@room_router.delete("/{room_id}")
def delete_room(
    room_id: int,
    db: Session = Depends(get_db),
) -> dict:
    room = db.query(Room).filter(Room.id == room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    db.delete(room)
    db.commit()
    return {"message": "Room deleted successfully"}
