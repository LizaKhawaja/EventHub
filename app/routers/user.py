from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from .. import models, schemas, utils, oauth2
from ..database import get_db

router = APIRouter(prefix="/users", tags=["Users"])

@router.post("/")
def createUser(user: schemas.Userbase, db: Session = Depends(get_db)):

    if db.query(models.User).filter(models.User.email == user.email).first():
        raise HTTPException(status_code=400, detail="Email already exists")
    
    hashed_password = utils.hash_pass(user.password)

    new_user = models.User(
    email=user.email,
    password=hashed_password,
    first_name=user.first_name,  
    last_name=user.last_name,    
    age=user.age,
    gender=user.gender,
    role=user.role
)

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
    "id": new_user.id,
    "first_name": new_user.first_name,
    "last_name": new_user.last_name,
    "email": new_user.email,
    "role": new_user.role
}


@router.get("/me", response_model=schemas.Userout)
def get_my_profile(
    current_user=Depends(oauth2.get_current_user)
):
    return current_user


@router.get("/me/bookings", response_model=list[schemas.BookingOut])
def get_my_bookings(
    db: Session = Depends(get_db),
    current_user=Depends(oauth2.get_current_user)
):
    if current_user.role != "attendee":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only attendees can view bookings"
        )

    bookings = db.query(models.Booking).filter(
        models.Booking.user_id == current_user.id
    ).all()

    if not bookings:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No bookings found"
        )

    return bookings

    

