from pydantic import BaseModel, EmailStr
from typing import Literal
from enum import Enum
from datetime import datetime

class userRole(str, Enum):
    attendee = "attendee"
    organizer = "organizer"

class Userbase(BaseModel):
    first_name: str
    last_name: str
    age: int
    email: EmailStr
    password: str
    gender: str
    role: userRole


class Userout(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: EmailStr
    role: userRole

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    id: int

class PerformerCreate(BaseModel):
    name: str
    bio: str | None = None
    type: str  

class PerformerOut(BaseModel):
    id: int
    name: str
    bio: str | None = None
    type: str

    class Config:
        from_attributes = True

class EventCreate(BaseModel):
    title: str
    description: str | None = None
    category: str
    organization_name: str
    status: str = "draft"
    start_datetime: datetime
    end_datetime: datetime
    venue_name: str
    city: str
    address: str | None = None
    total_capacity: int
    ticket_price: float
    performers: list[PerformerCreate] = []  

class EventOut(BaseModel):
    id: int
    title: str
    description: str | None = None
    category: str
    organization_name: str
    status: str
    start_datetime: datetime
    end_datetime: datetime
    venue_name: str
    city: str
    address: str | None = None
    total_capacity: int
    ticket_price: float
    organizer_id: int
    performers: list[PerformerOut] = []
    created_at: datetime

    class Config:
        from_attributes = True


class BookingOut(BaseModel):
    id: int
    event_id: int
    user_id: int
    status: str
    created_at: datetime

    class Config:
        from_attributes = True