from booking_db import BookingDB
from seed import seed_demo

def test_is_free():
    db = BookingDB(":memory:")
    # Arrange: Ali is in the bay 10:00 → 11:00
    db.conn.execute("""INSERT INTO bookings (client_id, service_id, date, start_time, end_time)
                       VALUES (1, 2, '2026-11-17', '10:00', '11:00')""")

    assert db.is_free("2026-11-17", "11:00", "11:45") == True     # E: starts when Ali leaves
    assert db.is_free("2026-11-17", "09:30", "10:30") == False    # D: overlaps the start
    assert db.is_free("2026-11-17", "10:30", "11:00") == False    # B: inside, ends with Ali
    assert db.is_free("2026-11-17", "09:30", "10:00") == True     # C: ends when Ali arrives
    assert db.is_free("2026-11-18", "10:00", "11:00") == True     # F: another day
    assert db.is_free("2026-11-17", "09:30", "13:00") == False    # G: covers Ali completely
    db.conn.close()


def test_add_booking():
    db = BookingDB(":memory:")
    # Arrange
    db.add_client("Ali", "0151 0000000", "ali@example.com")
    db.add_client("Sara", "0176 0000000", "sara@example.com")
    db.add_service("wash", 30, 25)          # id 1
    db.add_service("full wash", 60, 45)     # id 2

    # Act + Assert
    assert db.add_booking(1, 2, "2026-11-17", "10:00") == "ok"     # 10:00-11:00
    assert db.add_booking(2, 1, "2026-11-17", "10:30") == "taken"  # collides
    assert db.add_booking(2, 1, "2026-11-17", "11:00") == "ok"     # touches only
    assert db.add_booking(2, 2, "2026-11-17", "07:30") == "closed" # before opening
    assert db.add_booking(2, 2, "2026-11-17", "19:45") == "closed" # ends 20:45
    assert db.add_booking(2, 2, "2026-11-17", "19:00") == "ok"     # ends exactly 20:00
    assert db.add_booking(1, 99, "2026-11-17", "12:00") == "unknown_service"   # unknown service
    assert db.add_booking(99, 1, "2026-11-17", "12:00") == "unknown_client"    #unknown client
    # check the data too: only the 3 accepted bookings were saved
    count = db.conn.execute("SELECT COUNT(*) FROM bookings").fetchone()[0]
    assert count == 3
    db.conn.close()


def test_bookings_on():
    db = BookingDB(":memory:")
    # Arrange: added in the WRONG order on purpose, to prove ORDER BY works
    db.add_client("Ali", "0151 0000000", "ali@example.com")
    db.add_client("Sara", "0176 0000000", "sara@example.com")
    db.add_service("wash", 30, 25)
    db.add_service("full wash", 60, 45)
    db.add_booking(2, 1, "2026-11-17", "11:00")    # Sara, added first
    db.add_booking(1, 2, "2026-11-17", "10:00")    # Ali, added second
    db.add_booking(2, 2, "2026-11-20", "14:00")
    # Act + Assert
    assert db.bookings_on("2026-11-17") == [
        {"client": "Ali", "service": "full wash", "start": "10:00", "end": "11:00", "date" : "2026-11-17"},
        {"client": "Sara", "service": "wash", "start": "11:00", "end": "11:30", "date" : "2026-11-17" },
    ]
    assert db.bookings_on("2030-01-01") == []      # empty day → empty list, not an error

    assert db.bookings_on() == [
        {"client": "Ali", "service": "full wash", "start": "10:00", "end": "11:00", "date" : "2026-11-17"},
        {"client": "Sara", "service": "wash", "start": "11:00", "end": "11:30", "date" : "2026-11-17"},
        {"client": "Sara", "service": "full wash", "start": "14:00", "end": "15:00", "date" : "2026-11-20"}
    ]

    db.conn.close()

def test_delete_booking():
    db = BookingDB(":memory:")
    db.add_client("Ali", "0151 0000000", "ali@example.com")
    db.add_client("Sara", "0176 0000000", "sara@example.com")
    db.add_service("wash", 30, 25)
    db.add_service("full wash", 60, 45)
    db.add_booking(2, 1, "2026-11-17", "11:00")    # Sara, added first
    db.add_booking(1, 2, "2026-11-17", "10:00")    # Ali, added second
    count = db.conn.execute("SELECT COUNT(*) FROM bookings").fetchone()[0]
    assert count == 2      # Sara and ali's booking must still be there!

    assert db.delete_booking(1) == "ok"
    assert db.delete_booking(1) == "not_found"
    assert db.delete_booking(99) == "not_found"
    count = db.conn.execute("SELECT COUNT(*) FROM bookings").fetchone()[0]
    assert count == 1      # Sara's booking is gone

def test_free_slots():
    db=BookingDB(":memory:")
    db.add_client("Ali", "0151 0000000", "ali@example.com")
    #db.add_client("Sara", "0176 0000000", "sara@example.com")
    db.add_service("wash", 30, 25)
    db.add_service("full wash", 60, 45)
    db.add_booking(1, 2, "2026-11-17", "09:00")
    #db.add_booking(1, 2, "2026-11-17", "10:00")
    slots = db.free_slots("2026-11-17", 2)
    assert {"free": "08:00", "until": "09:00"} in slots       # ? touches the booking
    assert {"free": "08:30", "until": "09:30"} not in slots      # ? 🤔
    assert {"free": "09:00", "until": "10:00"} not in slots      # ?
    assert {"free": "09:30", "until": "10:30"} not in slots      # ? (the slot step=60 would miss!)
    assert slots[-1] == {"free": "19:00", "until": "20:00"}     # last possible start?

def test_add_client():
    db = BookingDB(":memory:")
    assert db.add_client("Ali", "0151 0000000", "ali@example.com") == "ok"
    assert db.add_client("Ali", "0151 0000000", "ali@example.com") == "duplicate_email"
    assert db.add_client("sara", "0151 0000000", "sara@example.com") == "ok"

    count =db.conn.execute("SELECT COUNT(*) FROM clients").fetchone()[0]
    assert count == 2

def test_seed_demo_runs_twice():
    db= BookingDB(":memory:")
    seed_demo(db)
    seed_demo(db)
    assert len(db.get_services()) == 2
    assert len(db.get_clients()) == 3

def test_bookings_by():
    db=BookingDB(":memory:")
    db.add_client("Ali", "0151 0000000", "ali@example.com")
    db.add_client("sara", "0151 0000000", "sara@example.com") 
    db.add_service("wash", 30, 25)          # id 1
    db.add_service("full wash", 60, 45)     # id 2
    db.add_client("Mo", "12340000", "mo@example.com")
    db.add_booking(2, 1, "2026-11-17", "11:00")
    db.add_booking(2, 2, "2026-11-17", "11:30")
    db.add_booking(1, 2, "2026-12-17", "10:00")
    db.add_booking(1, 2, "2026-12-10", "10:00")
    db.add_booking(1, 2, "2026-10-17", "10:00")
    dates = [b["date"] for b in db.bookings_by(1)]
    assert dates == ["2026-10-17", "2026-12-10", "2026-12-17"]
if __name__ == "__main__":
    test_is_free()
    test_add_booking()
    test_bookings_on()
    print("All tests passed ✅")
