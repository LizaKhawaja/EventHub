from sqlalchemy import Column, Integer, String, Text, TIMESTAMP, Float, text, ForeignKey, DateTime, Boolean
from .database import Base
from sqlalchemy.orm import relationship
import enum

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String(8), nullable=False)
    email = Column(String(100), nullable=False)
    password = Column(String(255), nullable=False)
    role = Column(String(10), nullable=False)

    created_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("now()"))
    events = relationship("Event", back_populates="organizer")
    bookings = relationship("Booking", back_populates="user")


class EventCategory(str, enum.Enum):
    music = "music"
    tech = "tech"
    food = "food"
    sports = "sports"
    educational = "educational"
    other = "other"

class EventStatus(str, enum.Enum):
    draft = "draft"
    published = "published"
    cancelled = "cancelled"

class PerformerType(str, enum.Enum):
    artist = "artist"
    speaker = "speaker"
    other = "other"


class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(50), nullable=False)
    organization_name = Column(String(200), nullable=False)
    status = Column(String(20), nullable=False, server_default="draft")

    start_datetime = Column(TIMESTAMP(timezone=True), nullable=False)
    end_datetime = Column(TIMESTAMP(timezone=True), nullable=False)

    venue_name = Column(String(200), nullable=False)
    city = Column(String(100), nullable=False)
    address = Column(String(300), nullable=True)

    total_capacity = Column(Integer, nullable=False)
    available_seats = Column(Integer, nullable=False)
    ticket_price = Column(Float, nullable=False)

    organizer_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    created_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("now()"))

    organizer = relationship("User", back_populates="events")
    performers = relationship("Performer", back_populates="event", cascade="all, delete-orphan")
    bookings = relationship("Booking", back_populates="event")


class Performer(Base):
    __tablename__ = "performers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    bio = Column(Text, nullable=True)
    type = Column(String(20), nullable=False)  

    event_id = Column(Integer, ForeignKey("events.id", ondelete="CASCADE"), nullable=False)

    event = relationship("Event", back_populates="performers")


class BookingStatus(str, enum.Enum):
    confirmed = "confirmed"
    waitlisted = "waitlisted"
    cancelled = "cancelled"

class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    event_id = Column(Integer, ForeignKey("events.id", ondelete="CASCADE"), nullable=False)
    status = Column(String(20), nullable=False, default="confirmed")
    created_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("now()"))

    user = relationship("User", back_populates="bookings")
    event = relationship("Event", back_populates="bookings")