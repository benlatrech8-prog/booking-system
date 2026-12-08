import os

from booking_db import BookingDB


def seed_demo(db):
    """Add demo data, but only if the database is empty."""
    # The guard makes this safe to run on every restart (no duplicates).
    if db.get_services():
        return

    db.add_service("wash", 30, 25)
    db.add_service("full wash", 60, 45)

    # Fake data only: this repo and the live demo are public.
    db.add_client("Ali", "0151 0000001", "ali@example.com")
    db.add_client("Sara", "0151 0000002", "sara@example.com")
    db.add_client("Jonas", "0151 0000003", "jonas@example.com")


if __name__ == "__main__":
    db = BookingDB(os.getenv("DB_FILE", "data/booking.db"))
    seed_demo(db)
    print(db.get_services())
