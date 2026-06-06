from flask import Flask, request, jsonify
import sqlite3
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# ---------- DB INIT ----------
def init_db():
    conn = sqlite3.connect("db.sqlite3")
    c = conn.cursor()

    # Rooms
    c.execute("""
    CREATE TABLE IF NOT EXISTS rooms (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT
    )
    """)

    # Slots
    c.execute("""
    CREATE TABLE IF NOT EXISTS slots (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        room_id INTEGER,
        time TEXT,
        is_booked INTEGER DEFAULT 0
    )
    """)

    # Users (🔥 ADDED ROLE)
    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        password TEXT,
        role TEXT DEFAULT 'user'
    )
    """)

    # Bookings
    c.execute("""
    CREATE TABLE IF NOT EXISTS bookings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        slot_id INTEGER
    )
              
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS equipment (
        id INTEGER PRIMARY KEY,
        room_id INTEGER,
        name TEXT,
        quantity INTEGER
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ---------- SEED ----------
def seed():
    conn = sqlite3.connect("db.sqlite3")
    c = conn.cursor()

    # Rooms
    c.execute("SELECT COUNT(*) FROM rooms")
    if c.fetchone()[0] == 0:
        c.execute("INSERT INTO rooms (name) VALUES ('Football')")
        c.execute("INSERT INTO rooms (name) VALUES ('Badminton')")

        slots = ["5-6 PM", "6-7 PM", "7-8 PM"]

        for s in slots:
            c.execute("INSERT INTO slots (room_id, time) VALUES (1, ?)", (s,))
            c.execute("INSERT INTO slots (room_id, time) VALUES (2, ?)", (s,))

    conn.commit()
    conn.close()

seed()

# ---------- CREATE ADMIN ----------
def create_admin():
    conn = sqlite3.connect("db.sqlite3")
    c = conn.cursor()

    c.execute("SELECT * FROM users WHERE email=?", ("admin@gmail.com",))
    if not c.fetchone():
        c.execute("""
        INSERT INTO users (name, email, password, role)
        VALUES (?, ?, ?, ?)
        """, ("Admin", "admin@gmail.com", "admin123", "admin"))

    conn.commit()
    conn.close()

create_admin()

# ---------- ROUTES ----------

@app.route("/rooms")
def rooms():
    conn = sqlite3.connect("db.sqlite3")
    c = conn.cursor()
    c.execute("SELECT * FROM rooms")
    data = c.fetchall()
    conn.close()
    return jsonify(data)

@app.route("/slots/<int:room_id>")
def slots(room_id):
    conn = sqlite3.connect("db.sqlite3")
    c = conn.cursor()
    c.execute("SELECT * FROM slots WHERE room_id=?", (room_id,))
    data = c.fetchall()
    conn.close()
    return jsonify(data)

# ---------- BOOK ----------
@app.route("/book", methods=["POST"])
def book():
    data = request.json
    slot_id = data["slot_id"]
    user_id = data["user_id"]

    conn = sqlite3.connect("db.sqlite3")
    c = conn.cursor()

    c.execute("SELECT is_booked FROM slots WHERE id=?", (slot_id,))
    slot = c.fetchone()

    if not slot:
        return jsonify({"error": "Slot not found"})

    if slot[0] == 1:
        return jsonify({"error": "Already booked"})

    # Book slot
    c.execute("UPDATE slots SET is_booked=1 WHERE id=?", (slot_id,))
    c.execute("INSERT INTO bookings (user_id, slot_id) VALUES (?, ?)", (user_id, slot_id))

    conn.commit()
    conn.close()

    return jsonify({"message": "Booked successfully"})

# ---------- CANCEL ----------
@app.route("/cancel/<int:booking_id>", methods=["DELETE"])
def cancel_booking(booking_id):
    conn = sqlite3.connect("db.sqlite3")
    c = conn.cursor()

    c.execute("SELECT slot_id FROM bookings WHERE id=?", (booking_id,))
    booking = c.fetchone()

    if not booking:
        return jsonify({"error": "Booking not found"})

    slot_id = booking[0]

    c.execute("DELETE FROM bookings WHERE id=?", (booking_id,))
    c.execute("UPDATE slots SET is_booked=0 WHERE id=?", (slot_id,))

    conn.commit()
    conn.close()

    return jsonify({"message": "Cancelled successfully"})

# ---------- HISTORY (USER SPECIFIC) ----------
@app.route("/history/<int:user_id>")
def history(user_id):
    conn = sqlite3.connect("db.sqlite3")
    c = conn.cursor()

    c.execute("""
    SELECT bookings.id, rooms.name, slots.time
    FROM bookings
    JOIN slots ON bookings.slot_id = slots.id
    JOIN rooms ON slots.room_id = rooms.id
    WHERE bookings.user_id=?
    """, (user_id,))

    data = c.fetchall()
    conn.close()

    return jsonify(data)

# ---------- REGISTER ----------
@app.route("/register", methods=["POST"])
def register():
    data = request.json

    conn = sqlite3.connect("db.sqlite3")
    c = conn.cursor()

    c.execute("""
    INSERT INTO users (name, email, password, role)
    VALUES (?, ?, ?, 'user')
    """, (data["name"], data["email"], data["password"]))

    conn.commit()
    conn.close()

    return jsonify({"message": "Registered successfully"})

# ---------- LOGIN (🔥 UPDATED) ----------
@app.route("/login", methods=["POST"])
def login():
    data = request.json

    conn = sqlite3.connect("db.sqlite3")
    c = conn.cursor()

    c.execute("""
    SELECT id, name, role FROM users
    WHERE email=? AND password=?
    """, (data["email"], data["password"]))

    user = c.fetchone()
    conn.close()

    if user:
        return jsonify({
            "user_id": user[0],
            "name": user[1],
            "role": user[2]
        })
    else:
        return jsonify({"error": "Invalid credentials"})

@app.route("/all_bookings")
def all_bookings():
    conn = sqlite3.connect("db.sqlite3")
    c = conn.cursor()

    c.execute("""
    SELECT bookings.id, users.name, rooms.name, slots.time
    FROM bookings
    JOIN users ON bookings.user_id = users.id
    JOIN slots ON bookings.slot_id = slots.id
    JOIN rooms ON slots.room_id = rooms.id
    """)

    data = c.fetchall()
    conn.close()

    return jsonify(data)



@app.route("/add_slot", methods=["POST"])
def add_slot():
    data = request.json
    conn = sqlite3.connect("db.sqlite3")
    c = conn.cursor()

    c.execute("INSERT INTO slots (room_id, time) VALUES (?, ?)",
              (data["room_id"], data["time"]))

    conn.commit()
    conn.close()

    return jsonify({"message": "Slot added"})

@app.route("/add_room", methods=["POST"])
def add_room():
    data = request.json

    conn = sqlite3.connect("db.sqlite3")
    c = conn.cursor()

    # check if room already exists
    c.execute("SELECT * FROM rooms WHERE name=?", (data["name"],))
    if c.fetchone():
        return jsonify({"error": "Room already exists"})

    c.execute("INSERT INTO rooms (name) VALUES (?)", (data["name"],))
    conn.commit()
    conn.close()

    return jsonify({"message": "Room added successfully"})

# ---------- RUN ----------
if __name__ == "__main__":
    app.run(debug=True)