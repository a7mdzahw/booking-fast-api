from fastapi import APIRouter, Depends, HTTPException
from db import get_db
from sqlalchemy.orm import Session
from models.reservation import Reservation, ReservationCreate, ReservationResponse
from models.user import User
from auth import get_current_user

reservation_router = APIRouter(prefix="/reservations", tags=["reservations"])


@reservation_router.get("/")
def get_reservations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ReservationResponse]:
    reservations = db.query(Reservation).all()
    return [
        ReservationResponse(
            id=reservation.id,
            room_name=reservation.room.name,
            username=reservation.user.username,
            start_date=reservation.start_date,
            end_date=reservation.end_date,
        )
        for reservation in reservations
    ]


@reservation_router.post("/")
def create_reservation(
    reservation: ReservationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ReservationResponse:
    # Use the authenticated user's ID instead of the provided user_id
    reservation = Reservation(
        room_id=reservation.room_id,
        user_id=current_user.id,
        start_date=reservation.start_date,
        end_date=reservation.end_date,
    )
    db.add(reservation)
    db.commit()
    db.refresh(reservation)
    return ReservationResponse(
        id=reservation.id,
        room_name=reservation.room.name,
        username=reservation.user.username,
        start_date=reservation.start_date,
        end_date=reservation.end_date,
    )


@reservation_router.delete("/{reservation_id}")
def delete_reservation(
    reservation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    reservation = db.query(Reservation).filter(Reservation.id == reservation_id).first()
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")
    # Only allow users to delete their own reservations
    if reservation.user_id != current_user.id:
        raise HTTPException(
            status_code=403, detail="You can only delete your own reservations"
        )
    db.delete(reservation)
    db.commit()
    return {"message": "Reservation deleted successfully"}


@reservation_router.get("/{reservation_id}")
def get_reservation(
    reservation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ReservationResponse:
    reservation = db.query(Reservation).filter(Reservation.id == reservation_id).first()
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")
    return ReservationResponse(
        id=reservation.id,
        room_name=reservation.room.name,
        username=reservation.user.username,
        start_date=reservation.start_date,
        end_date=reservation.end_date,
    )
