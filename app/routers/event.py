from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from .. import models, schemas, oauth2
from ..database import get_db
from typing import Optional

router = APIRouter(prefix="/events", tags=["Events"])


@router.post("/", response_model=schemas.EventOut, status_code=status.HTTP_201_CREATED)
def create_event(
    event: schemas.EventCreate,
    db: Session = Depends(get_db),
    current_user=Depends(oauth2.get_current_user)
):
    if current_user.role != "organizer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only organizers can create events"
        )

    new_event = models.Event(
    **event.model_dump(exclude={"performers"}),
    organizer_id=current_user.id,
    available_seats=event.total_capacity  
)
    db.add(new_event)
    db.flush()  

    for performer in event.performers:
        new_performer = models.Performer(
            **performer.model_dump(),
            event_id=new_event.id
        )
        db.add(new_performer)

    db.commit()
    db.refresh(new_event)
    return new_event

@router.get("/my", response_model=list[schemas.EventOut])
def get_my_events(
    db: Session = Depends(get_db),
    current_user=Depends(oauth2.get_current_user)
):
    if current_user.role != "organizer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only organizers can access this"
        )

    events = db.query(models.Event).filter(
        models.Event.organizer_id == current_user.id
    ).all()

    if not events:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No events found"
        )

    return events

@router.get("/{event_id}", response_model=schemas.EventOut)
def get_event(
    event_id: int,
    db: Session = Depends(get_db)
):
    event = db.query(models.Event).filter(
        models.Event.id == event_id,
        models.Event.status == "published"
    ).first()

    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    
    return event

@router.get("/", response_model=list[schemas.EventOut])
def get_events(
    city: Optional[str] = None,
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(models.Event).filter(models.Event.status == "published")

    if city:
        query = query.filter(models.Event.city.ilike(f"%{city}%"))
    
    if category:
        query = query.filter(models.Event.category.ilike(f"%{category}%"))

    events = query.all()

    if not events:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No events found"
        )
    
    return events


@router.get("/{event_id}/bookings", response_model=list[schemas.BookingOut])
def get_event_bookings(
    event_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(oauth2.get_current_user)
):
    if current_user.role != "organizer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only organizers can access this"
        )

    event = db.query(models.Event).filter(
        models.Event.id == event_id,
        models.Event.organizer_id == current_user.id
    ).first()

    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    bookings = db.query(models.Booking).filter(
        models.Booking.event_id == event_id
    ).all()

    if not bookings:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No bookings found for this event"
        )

    return bookings

@router.put("/{event_id}", response_model=schemas.EventOut)
def update_event(
    event_id: int,
    updated_event: schemas.EventCreate,
    db: Session = Depends(get_db),
    current_user=Depends(oauth2.get_current_user)
):
    if current_user.role != "organizer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only organizers can update events"
        )

    event = db.query(models.Event).filter(
        models.Event.id == event_id,
        models.Event.organizer_id == current_user.id
    ).first()

    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    db.query(models.Performer).filter(
        models.Performer.event_id == event_id
    ).delete()

    for performer in updated_event.performers:
        new_performer = models.Performer(
            **performer.model_dump(),
            event_id=event_id
        )
        db.add(new_performer)

    for key, value in updated_event.model_dump(exclude={"performers"}).items():
        setattr(event, key, value)

    db.commit()
    db.refresh(event)
    return event


@router.delete("/{event_id}", status_code=status.HTTP_200_OK)
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(oauth2.get_current_user)
):
    if current_user.role != "organizer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only organizers can delete events"
        )

    event = db.query(models.Event).filter(
        models.Event.id == event_id,
        models.Event.organizer_id == current_user.id
    ).first()

    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    event.status = "cancelled"
    db.commit()

    return {"message": "Event cancelled successfully"}