# Car Wash Booking System

![Tests](https://github.com/benlatrech8-prog/booking-system/actions/workflows/tests.yml/badge.svg)

Backend for a car wash booking system, built with Python, FastAPI and SQLite.

## 🚀 Live demo
**https://booking-system-8623.onrender.com/docs**

Try the API in your browser (Swagger UI).
Free hosting: the first request can take ~1 minute while the server wakes up,
and the demo data resets on every restart. Production would use PostgreSQL.

## Why
I had built a static frontend for a car wash. This project turns it into a
real application with a database and a backend.

## Database
Three tables:
- **clients**: name, phone, email
- **services**: the menu (name, duration in minutes, price)
- **bookings**: who booked which service, and when. Linked to clients and
  services with foreign keys.

## Business rules
- No double booking: a new booking can't overlap an existing one.
- Bookings only during opening hours (08:00–20:00).
- One account per email address.

## API
| Method | URL | What it does |
|---|---|---|
| GET | /services | List the services |
| GET | /bookings?date=YYYY-MM-DD | Bookings of one day |
| GET | /slots?date=...&service_id=... | Free time slots |
| POST | /clients | Add a client (201, 409 if the email exists) |
| POST | /bookings | Book (201, 400, 404, 409) |
| DELETE | /bookings/{id} | Cancel a booking |

## How to run
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    mkdir -p data
    python3 seed.py
    fastapi dev main.py

Then open http://127.0.0.1:8000/docs

## Run with Docker
    docker build -t booking-system .
    docker run -p 8000:8000 -v booking-data:/app/data booking-system

In another terminal, add the services once:

    docker exec <container-name> python seed.py

The database lives in the `booking-data` volume, so it survives when the
container is removed.

## Tests
    pytest

Tests run automatically on every push with GitHub Actions.

## Status
✅ Done:
- Database layer with SQLite
- REST API with FastAPI
- Booking with double-booking check and opening hours
- Cancel a booking and show free time slots
- Reject duplicate client emails (409)
- Tests with pytest + CI with GitHub Actions
- Docker image with a volume for the database

🚧 Next:
- Validate emails (reject empty or invalid ones)
- Soft delete: keep cancelled bookings with a status
- Deploy online
