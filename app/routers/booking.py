from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from .. import models, schemas, oauth2
from ..database import get_db

router = APIRouter(prefix="/bookings", tags=["Bookings"])


def get_confirmed_bookings_count(event_id: int, db: Session) -> int:
    return db.query(models.Booking).filter(
        models.Booking.event_id == event_id,
        models.Booking.status == "confirmed"
    ).count()


@router.post("/", response_model=schemas.BookingOut, status_code=status.HTTP_201_CREATED)
def create_booking(
    event_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(oauth2.get_current_user)
):
    if current_user.role != "attendee":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only attendees can book tickets"
        )

    event = db.query(models.Event).filter(
        models.Event.id == event_id,
        models.Event.status == "published"
    ).first()

    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    existing_booking = db.query(models.Booking).filter(
        models.Booking.user_id == current_user.id,
        models.Booking.event_id == event_id,
        models.Booking.status != "cancelled"
    ).first()

    if existing_booking:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already booked this event"
        )

    if event.available_seats > 0:
        booking_status = "confirmed"
        event.available_seats -= 1  
    else:
        booking_status = "waitlisted"  

    new_booking = models.Booking(
        user_id=current_user.id,
        event_id=event_id,
        status=booking_status
    )

    db.add(new_booking)
    db.commit()
    db.refresh(new_booking)
    return new_booking


@router.delete("/{booking_id}", status_code=status.HTTP_200_OK)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(oauth2.get_current_user)
):
    booking = db.query(models.Booking).filter(
        models.Booking.id == booking_id,
        models.Booking.user_id == current_user.id
    ).first()

    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )

    if booking.status == "cancelled":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Booking already cancelled"
        )

    was_confirmed = booking.status == "confirmed"
    booking.status = "cancelled"

    if was_confirmed:
        waitlisted = db.query(models.Booking).filter(
            models.Booking.event_id == booking.event_id,
            models.Booking.status == "waitlisted"
        ).order_by(models.Booking.created_at).first()

        if waitlisted:
            waitlisted.status = "confirmed"
            db.commit()
            return {"message": "Booking cancelled and waitlisted user promoted"}
        else:
            event = db.query(models.Event).filter(
                models.Event.id == booking.event_id
            ).first()
            event.available_seats += 1

    db.commit()
    return {"message": "Booking cancelled successfully"}


@router.get("/my", response_model=list[schemas.BookingOut])
def my_bookings(
    db: Session = Depends(get_db),
    current_user=Depends(oauth2.get_current_user)
):
    bookings = db.query(models.Booking).filter(
        models.Booking.user_id == current_user.id
    ).all()

    if not bookings:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No bookings found"
        )

    return bookings