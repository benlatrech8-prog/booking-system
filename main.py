from fastapi import FastAPI, HTTPException      # FastAPI = the reception desk, HTTPException = to send error codes
from pydantic import BaseModel, EmailStr        # to describe the shape of the JSON body
from booking_db import BookingDB                # my database class (booking_db.py → booking_db)
from seed import seed_demo
import os                              # at the top with the other imports

os.makedirs("data", exist_ok=True)     # create data/ if it doesn't exist

# Line 1: read the sticky note 📝 called DB_FILE.
#   "DB_FILE"          → the NAME of the note (quotes: it's a name, a label 🏷️)
#   "data/booking.db"  → the DEFAULT: used only if the note doesn't exist
# The result goes into the box 📦 db_file.
db_file = os.getenv("DB_FILE", "data/booking.db")

app = FastAPI()                                 # create the reception desk 🛎️

# Line 2: give BookingDB what's INSIDE the box.
#   db_file without quotes → Python opens the box and uses its value
db = BookingDB(db_file)                    # open the book 📒 (a real file: data stays)

seed_demo(db)
# --- the shape of the "paper" the client sends for a booking 📝 ---
class BookingRequest(BaseModel):
    client_id: int
    service_id: int
    date: str          # "YYYY-MM-DD"
    start_time: str    # "HH:MM"
# --- GET / : just to check the API is alive ---
@app.get("/")                                   # GET + URL "/"
def home():
    return {"message": "Car wash API is running"}       # dict → JSON, status 200


# --- GET /services : show the menu 📋 ---
@app.get("/services")                           # GET + URL "/services"
def list_services():
    return db.get_services()                    # ask the book, return the list → JSON, 200


# --- GET /bookings?date=... : bookings of one day 📅 ---
@app.get("/bookings")                           # GET + URL "/bookings"
def list_bookings(date: str | None = None):     # "date" is not in the URL path → FastAPI reads it after "?" str | None = "a string, or nothing" (the type)
    return db.bookings_on(date)                 # empty day → [] with 200 (not 404!)
                                                # no date at all → 422 automatically (FastAPI)


# --- POST /bookings : create a booking 🔒 ---
@app.post("/bookings", status_code=201)         # POST + same URL, success = 201 Created
def create_booking(booking: BookingRequest):    # FastAPI: JSON body → Pydantic → object "booking" 📦
    result = db.add_booking(booking.client_id, booking.service_id,
                            booking.date, booking.start_time)   # values come OUT of the box
    if result == "unknown_client":
        raise HTTPException(status_code=404, detail="This client doesn't exist")
    if result == "unknown_service":
        raise HTTPException(status_code=404, detail="This service doesn't exist")
    if result == "closed":
        raise HTTPException(status_code=400, detail="We are open from 08:00 to 20:00")
    if result == "taken":
        raise HTTPException(status_code=409, detail="This time slot is already taken")
    return {"message": "Booking created"}       # only "ok" reaches here → 201

class ClientRequest(BaseModel):
    name: str
    phone: str
    email: EmailStr
@app.post("/clients",status_code=201)
def create_client(client: ClientRequest):
    result = db.add_client(client.name, client.phone, client.email)
    if result == "duplicate_email":
        raise HTTPException(status_code=409, detail="This email is already registered")
    return{"message": "client added"}

@app.delete("/bookings/{booking_id}")
def cancel_booking(booking_id: int):
    result= db.delete_booking(booking_id)
    if result == "not_found":
        raise HTTPException(status_code=404, detail="This booking doesn't exist ")
    return {"message": "Booking deleted"}

@app.get("/slots")
def slots_on(date: str, service_id: int):
    slots= db.free_slots(date, service_id)
    if slots is None:
        raise HTTPException(status_code=404, detail="This service doesn't exist")
    return slots

@app.get("/clients")
def list_clients():
    return db.get_clients()

@app.get("/clients/{client_id}")
def client_by_id(client_id: int):
    result = db.get_client(client_id)
    if result is None:
        raise HTTPException(status_code= 404 ,detail="This client doesn't exist")
    return result
@app.get("/clients/{client_id}/bookings")
def bookings_for(client_id: int):
    result = db.bookings_by(client_id)
    if result is None:
        raise HTTPException(status_code = 404 , detail="This client doesn't exist")
    return result

@app.get("/services/{service_id}")
def get_service_by_id(service_id: int):
    result=db.get_service(service_id)
    if result is None:
        raise HTTPException(status_code = 404, detail="This service doesn't exist")
    return result
