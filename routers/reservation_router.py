from fastapi import APIRouter, Depends, HTTPException
from db import get_db
from sqlalchemy.orm import Session
from models.reservation import (
    Reservation,
    ReservationCreate,
    ReservationResponse,
    AvailableSlot,
    GetReservation,
    CancelReservation,
    UpdateReservationStatus,
    ReservationStatus,
)
from models.user import User
from datetime import datetime, time, date, timedelta

# from auth import get_current_user
from clerk import get_current_clerk_user

reservation_router = APIRouter(prefix="/reservations", tags=["reservations"])


@reservation_router.get("/")
def get_reservations(
    current_user=Depends(get_current_clerk_user),
    db: Session = Depends(get_db),
) -> list[ReservationResponse]:
    print("Current Clerk User:", current_user)
    reservations = db.query(Reservation).all()
    return [
        ReservationResponse(
            id=reservation.id,
            room_name=reservation.room.name,
            username=reservation.user.username,
            start_date=reservation.start_date,
            end_date=reservation.end_date,
            status=reservation.status,
        )
        for reservation in reservations
    ]


@reservation_router.post("/")
def create_reservation(
    reservation: ReservationCreate,
    current_user: User = Depends(get_current_clerk_user),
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
        status=reservation.status,
    )


def generate_slots(
    date: date, open: time, close: time, interval: int = 30
) -> list[AvailableSlot]:
    slots = []

    start = datetime.now()
    start = (
        start if start > datetime.combine(date, open) else datetime.combine(date, open)
    )
    end = datetime.combine(date, close)

    while start < end:
        incremented_start = start + timedelta(minutes=interval)

        slots.append(
            AvailableSlot(
                id=start.isoformat(),
                start=start,
                end=incremented_start,
            )
        )
        start = incremented_start
    return slots


@reservation_router.get("/available")
def get_available_slots(
    room_id: int,
    date: str,
    db: Session = Depends(get_db),
) -> list[AvailableSlot]:
    # pass open as date at 9am and close as date at 5pm
    date_obj = datetime.fromisoformat(date)

    slots: list[AvailableSlot] = generate_slots(
        date_obj.date(),
        time(9),
        time(17),
    )

    current_reservations = db.query(Reservation).all()

    print("Slots:", slots)
    print("Current Reservations:", current_reservations)

    available_slots = [
        AvailableSlot(
            id=slot.id,
            start=slot.start,
            end=slot.end,
            available=True,
        )
        for slot in slots
    ]
    return available_slots



@reservation_router.post("/cancel")
def cancel_reservation(
    cancel_reservation: CancelReservation,
    current_user: User = Depends(get_current_clerk_user),
    db: Session = Depends(get_db),
) -> dict:
    reservation_id = cancel_reservation.reservation_id
    reservation = db.query(Reservation).filter(Reservation.id == reservation_id).first()
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")
    # Only allow users to delete their own reservations
    if reservation.user_id != current_user.id:
        raise HTTPException(
            status_code=403, detail="You can only delete your own reservations"
        )
    reservation.status = ReservationStatus.CANCELLED
    db.commit()
    return {"message": "Reservation Cancelled successfully"}


@reservation_router.get("/{reservation_id}")
def get_reservation(
    reservation_id: int,
    current_user: User = Depends(get_current_clerk_user),
    db: Session = Depends(get_db),
) -> GetReservation:
    reservation = db.query(Reservation).filter(Reservation.id == reservation_id).first()
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")
    return GetReservation(
        id=reservation.id,
        room_id=reservation.room_id,
        day=reservation.start_date.date(),
        room_name=reservation.room.name,
        username=reservation.user.username,
        start_date=reservation.start_date,
        end_date=reservation.end_date,
        status=reservation.status,
    )


@reservation_router.put("/{reservation_id}")
def update_reservation(
    reservation_id: int,
    reservation_data: ReservationCreate,
    current_user: User = Depends(get_current_clerk_user),
    db: Session = Depends(get_db),
) -> GetReservation:
    reservation = db.query(Reservation).filter(Reservation.id == reservation_id).first()

    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")

    reservation.room_id = reservation_data.room_id
    reservation.start_date = reservation_data.start_date
    reservation.end_date = reservation_data.end_date
    reservation.status = reservation_data.status

    db.commit()
    db.refresh(reservation)
    return GetReservation(
        id=reservation.id,
        room_id=reservation.room_id,
        day=reservation.start_date.date(),
        room_name=reservation.room.name,
        username=reservation.user.username,
        start_date=reservation.start_date,
        end_date=reservation.end_date,
        status=reservation.status,
    )



@reservation_router.delete("/{reservation_id}")
def delete_reservation(
    reservation_id: int,
    current_user: User = Depends(get_current_clerk_user),
    db: Session = Depends(get_db),
) -> dict:
    reservation = db.query(Reservation).filter(Reservation.id == reservation_id).first()
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")
    db.delete(reservation)
    db.commit()
    return {"message": "Reservation deleted successfully"}


@reservation_router.patch("/{reservation_id}/status")
def update_reservation_status(
    reservation_id: int,
    updater: UpdateReservationStatus,
    current_user: User = Depends(get_current_clerk_user),
    db: Session = Depends(get_db),
) -> dict:
    reservation = db.query(Reservation).filter(Reservation.id == reservation_id).first()
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")
    reservation.status = updater.status
    db.commit()
    return {"message": "Reservation status updated successfully"}
