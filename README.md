# EventHub API

A backend REST API for managing events, bookings, and users — built as a personal project to practice FastAPI and PostgreSQL.

## About

I built this project to get hands-on experience with building a real-world backend system. It handles everything from user authentication to event creation and ticket booking with a waitlist system.

## Tech Stack

- **Python** with FastAPI
- **PostgreSQL** for database
- **SQLAlchemy** as ORM
- **Alembic** for database migrations
- **JWT** for authentication
- **Pydantic** for data validation

## Features

- User signup & login with JWT authentication
- Role-based access (Admin, Organizer, Attendee)
- Organizers can create and manage events with multiple performers
- Attendees can browse and filter events by city and category
- Ticket booking system with automatic waitlist management
- Organizer dashboard to view bookings and manage events
- User profile with booking history

## Project Structure
EventHub/
├── app/
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── database.py
│   ├── utils.py
│   ├── oauth2.py
│   ├── config.py
│   └── routers/
│       ├── user.py
│       ├── auth.py
│       ├── event.py
│       └── booking.py
├── alembic/
├── .gitignore
└── requirements.txt

## Getting Started

1. Clone the repo
```bash
git clone https://github.com/LizaKhawaja/EventHub.git
cd EventHub
```

2. Create a virtual environment
```bash
python -m venv venv
venv\Scripts\activate
```

3. Install dependencies
```bash
pip install -r requirements.txt
```

4. Create a `.env` file in the root folder
DATABASE_URL=postgresql://your_user:your_password@localhost/your_db
SECRET_KEY=your_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

5. Run migrations
```bash
alembic upgrade head
```

6. Start the server
```bash
uvicorn app.main:app --reload
```

7. Open API docs
http://127.0.0.1:8000/docs

## API Endpoints

### Auth
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/users/` | Sign up |
| POST | `/login` | Login & get token |

### Events
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/events/` | Get all events |
| GET | `/events/{id}` | Get single event |
| GET | `/events/?city=Karachi` | Filter by city |
| GET | `/events/?category=music` | Filter by category |
| POST | `/events/` | Create event (organizer) |
| PUT | `/events/{id}` | Update event (organizer) |
| DELETE | `/events/{id}` | Cancel event (organizer) |

### Bookings
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/bookings/` | Book a ticket |
| DELETE | `/bookings/{id}` | Cancel booking |
| GET | `/bookings/my` | My bookings |

### Organizer Dashboard
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/events/my` | My events |
| GET | `/events/{id}/bookings` | Event bookings |

### User Profile
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/users/me` | My profile |
| GET | `/users/me/bookings` | My booking history |

## Notes

- This is a backend-only project — no frontend
- API documentation is available via Swagger UI at `/docs`
- Passwords are hashed using SHA-256 with salt

## Author

**Liza Khawaja**  
GitHub: [@LizaKhawaja](https://github.com/LizaKhawaja)