import eventlet
eventlet.monkey_patch()
from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_socketio import SocketIO
import pyodbc
import os
import bcrypt
import re

def is_strong_password(password):
    return re.match(
        r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&]).{8,}$',
        password
    )

from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")


# ================= DB CONNECTION =================

def get_connection():
    driver = os.getenv("DB_DRIVER", "ODBC Driver 17 for SQL Server")
    server = os.getenv("DB_SERVER", "localhost")
    database = os.getenv("DB_NAME", "ClubFuse")
    trusted = os.getenv("DB_TRUSTED_CONNECTION", "yes").lower() in ("1", "true", "yes", "y")
    trust_cert = os.getenv("DB_TRUST_SERVER_CERTIFICATE", "yes").lower() in ("1", "true", "yes", "y")

    parts = [
        f"DRIVER={{{driver}}};",
        f"SERVER={server};",
        f"DATABASE={database};",
    ]

    if trusted:
        parts.append("Trusted_Connection=yes;")
    else:
        user = os.getenv("DB_USER")
        password = os.getenv("DB_PASSWORD")
        if not user or not password:
            raise RuntimeError("DB_USER and DB_PASSWORD must be set when DB_TRUSTED_CONNECTION=no")
        parts.append(f"UID={user};")
        parts.append(f"PWD={password};")

    if trust_cert:
        parts.append("TrustServerCertificate=yes;")

    return pyodbc.connect("".join(parts))

@app.route("/api/departments")
def get_departments():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT dept_id, dept_name
    FROM ClubFuse.dbo.Department
    ORDER BY dept_name
""")

    rows = cursor.fetchall()
    conn.close()

    return jsonify([
        {
            "dept_id": row[0],
            "dept_name": row[1]
        }
        for row in rows
    ])
 

# ================= HEALTH CHECK =================

@app.route("/")
def home():
    return jsonify({"status": "Backend running"})

# ================= CLUB LIST =================

@app.route("/api/clubs")
def get_clubs():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            c.club_id,
            c.name,
            c.category,
            c.description,
            (SELECT COUNT(*) FROM ClubFuse.dbo.ClubMembers cm WHERE cm.club_id = c.club_id) AS member_count,
            (SELECT COUNT(*) FROM ClubFuse.dbo.Events ev WHERE ev.club_id = c.club_id) AS event_count,
            (SELECT TOP 1 ev.title + ' - ' + CONVERT(varchar, ev.date, 107)
             FROM ClubFuse.dbo.Events ev WHERE ev.club_id = c.club_id AND ev.date >= GETDATE()
             ORDER BY ev.date) AS next_event
        FROM ClubFuse.dbo.Clubs c
        ORDER BY c.name
    """)
    rows = cursor.fetchall()
    conn.close()
    return jsonify([{
        "club_id": r[0],
        "name": r[1],
        "category": r[2] or "general",
        "description": r[3] or "",
        "members": r[4],
        "events": r[5],
        "nextEvent": r[6] or "No upcoming events"
    } for r in rows])


@app.route("/api/clubs/<int:club_id>")
def get_club_detail(club_id):
    conn = get_connection()
    cursor = conn.cursor()

    # Club info
    cursor.execute("""
        SELECT c.club_id, c.name, c.category, c.description,
            (SELECT COUNT(*) FROM ClubFuse.dbo.ClubMembers cm WHERE cm.club_id = c.club_id) AS member_count
        FROM ClubFuse.dbo.Clubs c
        WHERE c.club_id = ?
    """, (club_id,))
    club_row = cursor.fetchone()

    if not club_row:
        conn.close()
        return jsonify({"error": "Club not found"}), 404

    # Upcoming events
    cursor.execute("""
        SELECT event_id, title, date, venue, description, time
        FROM ClubFuse.dbo.Events
        WHERE club_id = ? AND date >= GETDATE()
        ORDER BY date
    """, (club_id,))
    events = cursor.fetchall()

    # Mentor (coordinator)
    cursor.execute("""
        SELECT s.name
        FROM ClubFuse.dbo.ClubMembers cm
        JOIN Student s ON cm.student_id = s.student_id
        WHERE cm.club_id = ? AND cm.role_id = 2
    """, (club_id,))
    mentor_row = cursor.fetchone()

    conn.close()

    return jsonify({
        "club_id": club_row[0],
        "name": club_row[1],
        "category": club_row[2] or "general",
        "description": club_row[3] or "",
        "members": club_row[4],
        "mentor": mentor_row[0] if mentor_row else "Not assigned",
        "events": [{
            "event_id": e[0],
            "title": e[1],
            "date": str(e[2]) if e[2] else "",
            "venue": e[3] or "",
            "description": e[4] or "",
            "time": e[5] or ""
        } for e in events]
    })

# ================= SIGNUP =================
# @app.route("/api/signup", methods=["POST"])
# def signup():
#     data = request.json
#     try:
#         conn = get_connection()
#         cursor = conn.cursor()

#         cursor.execute("""
#             INSERT INTO ClubFuse.dbo.Student (student_id, name, email, dept, phone_no)
#             VALUES (?, ?, ?, ?, ?)
#         """, (
#             data["student_id"],
#             data["name"],
#             data["email"],
#             data["dept"],
#             data["phone"]
#         ))

#         # ✅ Plain password
#         cursor.execute("""
#             INSERT INTO Auth (student_id, password, role_id)
#             VALUES (?, ?, ?)
#         """, (
#             data["student_id"],
#             data["password"],
#             data["role_id"]
#         ))

#         if data["role_id"] == 2:
#             cursor.execute("""
#                 INSERT INTO ClubMembers (club_id, student_id, role_id, membership_status)
#                 VALUES (?, ?, 2, 'active')
#             """, (
#                 data["club_id"],
#                 data["student_id"]
#             ))

#         conn.commit()
#         conn.close()

#         return jsonify({"status": "success"})

#     except Exception as e:
#         return jsonify({"error": str(e)}), 500
# @app.route("/api/signup", methods=["POST"])
# def signup():
#     data = request.json
#     try:
#         # 🔐 PASSWORD VALIDATION
#         if not is_strong_password(data["password"]):
#             return jsonify({
#                 "error": "Password must be 8+ chars with uppercase, lowercase, number & special character"
#             }), 400

#         # 🔐 HASH PASSWORD
#         hashed_password = bcrypt.hashpw(
#             data["password"].encode("utf-8"),
#             bcrypt.gensalt()
#         ).decode("utf-8")

#         conn = get_connection()
#         cursor = conn.cursor()

#         # Insert student
#         cursor.execute("""
#             INSERT INTO ClubFuse.dbo.Student (student_id, name, email, dept, phone_no)
#             VALUES (?, ?, ?, ?, ?)
#         """, (
#             data["student_id"],
#             data["name"],
#             data["email"],
#             data["dept"],
#             data["phone"]
#         ))

#         # ✅ Store HASHED password (NOT plain)
#         cursor.execute("""
#             INSERT INTO Auth (student_id, password, role_id)
#             VALUES (?, ?, ?)
#         """, (
#             data["student_id"],
#             hashed_password,
#             data["role_id"]
#         ))

#         # Coordinator → ClubMembers
#         if data["role_id"] == 2:
#             cursor.execute("""
#                 INSERT INTO ClubMembers (club_id, student_id, role_id, membership_status)
#                 VALUES (?, ?, 2, 'active')
#             """, (
#                 data["club_id"],
#                 data["student_id"]
#             ))

#         conn.commit()
#         conn.close()

#         return jsonify({"status": "success"})

#     except Exception as e:
#         return jsonify({"error": str(e)}), 500  

@app.route("/api/signup", methods=["POST"])
def signup():
    data = request.json
    try:
        # 🔹 BASIC VALIDATION
        if not data.get("email") or not data.get("password"):
            return jsonify({"error": "Email and password required"}), 400

        email = data["email"].strip().lower()
        student_id = data["student_id"].strip()

        # 🔐 PASSWORD VALIDATION
        if not is_strong_password(data["password"]):
            return jsonify({
                "error": "Password must be 8+ chars with uppercase, lowercase, number & special character"
            }), 400

        conn = get_connection()
        cursor = conn.cursor()

        # 🔴 DUPLICATE EMAIL CHECK
        cursor.execute("SELECT 1 FROM Student WHERE email = ?", (email,))
        if cursor.fetchone():
            conn.close()
            return jsonify({"error": "Email already registered"}), 400

        # 🔴 DUPLICATE STUDENT ID CHECK
        cursor.execute("SELECT 1 FROM Student WHERE student_id = ?", (student_id,))
        if cursor.fetchone():
            conn.close()
            return jsonify({"error": "Student ID already exists"}), 400

        # 🔐 HASH PASSWORD
        hashed_password = bcrypt.hashpw(
            data["password"].encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        # ✅ Insert student
        cursor.execute("""
            INSERT INTO ClubFuse.dbo.Student (student_id, name, email, dept, phone_no)
            VALUES (?, ?, ?, ?, ?)
        """, (
            student_id,
            data["name"].strip(),
            email,
            data["dept"].strip(),
            data["phone"]
        ))

        # ✅ Insert auth
        cursor.execute("""
            INSERT INTO Auth (student_id, password, role_id)
            VALUES (?, ?, ?)
        """, (
            student_id,
            hashed_password,
            data["role_id"]
        ))

        # ✅ Coordinator → ClubMembers
        if data["role_id"] == 2:
            cursor.execute("""
                INSERT INTO ClubMembers (club_id, student_id, role_id, membership_status)
                VALUES (?, ?, 2, 'active')
            """, (
                data["club_id"],
                student_id
            ))

        conn.commit()
        conn.close()

        return jsonify({"status": "success"})

    except Exception as e:
        # ❌ Don't expose raw DB error in production
        return jsonify({"error": "Signup failed"}), 500
# ================= LOGIN =================



@app.route("/api/login", methods=["POST"])
def login():
    data = request.json
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # 🔹 Get user by email ONLY (no password here)
        cursor.execute("""
            SELECT 
                s.student_id,
                s.name,
                a.password,
                a.role_id,
                r.role_name
            FROM Student s
            JOIN Auth a ON s.student_id = a.student_id
            JOIN Role r ON a.role_id = r.role_id
            WHERE s.email = ?
        """, (data["email"],))

        row = cursor.fetchone()
        conn.close()

        # 🔐 Check password using bcrypt
        if row:
            stored_password = row[2]

            if bcrypt.checkpw(
                data["password"].encode("utf-8"),
                stored_password.encode("utf-8")
            ):
                return jsonify({
                    "status": "success",
                    "student_id": row[0],
                    "name": row[1],
                    "role_id": row[3],
                    "role_name": row[4]
                })

        return jsonify({"status": "failed"}), 401

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ================= STUDENT DASHBOARD =================

@app.route("/api/dashboard/student/<student_id>")
def student_dashboard(student_id):
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT TOP 3
                c.club_id,
                c.name AS club_name,
                c.category AS club_category,
                e.title AS event_title,
                e.date AS event_date
            FROM ClubFuse.dbo.Events e
            JOIN ClubFuse.dbo.Clubs c ON e.club_id = c.club_id
            ORDER BY e.date DESC
        """)

        rows = cursor.fetchall()
        columns = [col[0] for col in cursor.description]
        conn.close()

        return jsonify([dict(zip(columns, row)) for row in rows])

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ================= COORDINATOR DASHBOARD =================

@app.route("/api/dashboard/coordinator/<student_id>")
def coordinator_dashboard(student_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM Coordinator_Dashboard_Data
        WHERE student_id = ?
    """, (student_id,))

    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]
    conn.close()
    return jsonify([dict(zip(columns, row)) for row in rows])

# ================= CREATE EVENT (ONLY COORDINATOR) =================

@app.route("/api/create-event", methods=["POST"])
def create_event():
    data = request.json
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 1
            FROM ClubFuse.dbo.ClubMembers
            WHERE student_id = ? AND club_id = ? AND role_id = 2
        """, (
            data["student_id"],
            data["club_id"]
        ))

        if not cursor.fetchone():
            return jsonify({"error": "Not authorized"}), 403

        cursor.execute("""
            INSERT INTO Events (club_id, title, date, venue, description, type, time)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            data["club_id"],
            data["title"],
            data["date"],
            data["venue"],
            data["description"],
            data.get("type", "technical"),
            data.get("time", "")
        ))

        # Notify all followers of this club about the new event
        cursor.execute("SELECT student_id FROM ClubFollowers WHERE club_id = ?", (data["club_id"],))
        follower_ids = [row[0] for row in cursor.fetchall()]
        club_name_row = cursor.execute("SELECT name FROM Clubs WHERE club_id=?", (data["club_id"],)).fetchone()
        club_name = club_name_row[0] if club_name_row else "Your Club"
        # Insert notifications into DB
        for fid in follower_ids:
            _insert_notification(cursor, fid,
                f"New event '{data['title']}' has been created by {club_name}!")

        # Emit event to frontend (all connected clients)
        socketio.emit("new-event", {"title": data["title"], "clubName": club_name})
        conn.commit()
        conn.close()
        return jsonify({"status": "success"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/events/<int:event_id>", methods=["DELETE"])
def delete_event(event_id):
    student_id = request.args.get("student_id")

    if not student_id:
        return jsonify({"error": "Missing student_id"}), 400

    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Fetch event + club info BEFORE deleting so we can notify
        cursor.execute("""
            SELECT e.title, e.club_id, c.name
            FROM ClubFuse.dbo.Events e
            JOIN ClubFuse.dbo.Clubs c ON e.club_id = c.club_id
            WHERE e.event_id = ?
        """, (event_id,))
        meta = cursor.fetchone()

        if not meta:
            conn.close()
            return jsonify({"error": "Event not found"}), 404

        event_title, club_id, club_name = meta

        # Verify the student is a coordinator of this club
        cursor.execute("""
            SELECT 1 FROM ClubFuse.dbo.ClubMembers
            WHERE club_id = ? AND student_id = ? AND role_id = 2
        """, (club_id, student_id))

        if not cursor.fetchone():
            conn.close()
            return jsonify({"error": "Not authorized"}), 403

        # Delete the event
        cursor.execute("DELETE FROM ClubFuse.dbo.Events WHERE event_id = ?", (event_id,))

        # Notify all followers about cancellation
        cursor.execute("""
            SELECT student_id FROM ClubFollowers WHERE club_id = ?
        """, (club_id,))
        follower_ids = [row[0] for row in cursor.fetchall()]
        for fid in follower_ids:
            _insert_notification(cursor, fid,
                f"Event '{event_title}' by {club_name} has been cancelled.")

        conn.commit()
        conn.close()
        return jsonify({"status": "event_deleted"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ================= EVENTS =================



from datetime import date, time
from flask import jsonify

# ================= STUDENT EVENTS =================
@app.route("/api/events/student/<student_id>")
def get_events_for_student(student_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            e.event_id,
            e.title,
            e.date,
            e.venue,
            e.description,
            c.name AS club_name,
            e.time
        FROM ClubFuse.dbo.Events e
        JOIN ClubFuse.dbo.Clubs c ON e.club_id = c.club_id
        ORDER BY e.date
    """)

    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]

    result = []

    for row in rows:
        row_dict = dict(zip(columns, row))

        # Convert DATE
        if isinstance(row_dict.get("date"), date):
            row_dict["date"] = row_dict["date"].isoformat()

        # Convert TIME
        if isinstance(row_dict.get("time"), time):
            row_dict["time"] = row_dict["time"].strftime("%H:%M:%S")

        # Optional combined datetime
        if row_dict.get("date") and row_dict.get("time"):
            row_dict["datetime"] = f"{row_dict['date']} {row_dict['time']}"

        result.append(row_dict)

    conn.close()
    return jsonify(result)


# ================= COORDINATOR EVENTS =================
@app.route("/api/events/coordinator/<student_id>")
def get_events_for_coordinator(student_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            e.event_id,
            e.title,
            e.date,
            e.venue,
            e.description,
            c.name AS club_name,
            e.time
        FROM ClubFuse.dbo.Events e
        JOIN ClubFuse.dbo.Clubs c ON e.club_id = c.club_id
        JOIN ClubMembers cm ON c.club_id = cm.club_id
        WHERE cm.student_id = ? AND cm.role_id = 2
        ORDER BY e.date
    """, (student_id,))

    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]

    result = []

    for row in rows:
        row_dict = dict(zip(columns, row))

        # Convert DATE
        if isinstance(row_dict.get("date"), date):
            row_dict["date"] = row_dict["date"].isoformat()

        # Convert TIME
        if isinstance(row_dict.get("time"), time):
            row_dict["time"] = row_dict["time"].strftime("%H:%M:%S")

        # Optional combined datetime
        if row_dict.get("date") and row_dict.get("time"):
            row_dict["datetime"] = f"{row_dict['date']} {row_dict['time']}"

        result.append(row_dict)

    conn.close()
    return jsonify(result)
# ================= CLUB FOLLOW / UNFOLLOW =================

def _insert_notification(cursor, student_id, message):
    """Helper: insert one notification row for a student."""
    cursor.execute("""
        INSERT INTO Notifications (student_id, message, read_status, sent_time)
        VALUES (?, ?, 'unread', GETDATE())
    """, (student_id, message))

@app.route("/api/clubs/follow", methods=["POST"])
def follow_club():
    data = request.json
    student_id = data.get("student_id")
    club_id    = data.get("club_id")
    club_name  = data.get("club_name", "a club")

    if not student_id or not club_id:
        return jsonify({"error": "Missing student_id or club_id"}), 400

    try:
        conn   = get_connection()
        cursor = conn.cursor()

        # Upsert: ignore if already following
        cursor.execute("""
            IF NOT EXISTS (
                SELECT 1 FROM ClubFollowers WHERE club_id=? AND student_id=?
            )
            BEGIN
                INSERT INTO ClubFollowers (club_id, student_id) VALUES (?, ?)
            END
        """, (club_id, student_id, club_id, student_id))

        # Notify the follower themselves
        _insert_notification(cursor, student_id,
            f"You are now following {club_name}!")

        conn.commit()
        conn.close()
        return jsonify({"status": "following"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


    
@app.route("/api/clubs/unfollow", methods=["POST"])
def unfollow_club():
    data       = request.json
    student_id = data.get("student_id")
    club_id    = data.get("club_id")

    if not student_id or not club_id:
        return jsonify({"error": "Missing student_id or club_id"}), 400

    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            DELETE FROM ClubFollowers WHERE club_id=? AND student_id=?
        """, (club_id, student_id))
        conn.commit()
        conn.close()
        return jsonify({"status": "unfollowed"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# @app.route("/api/clubs/following/<student_id>")
# def get_following(student_id):
#     """Return list of club_ids the student follows."""
#     try:
#         conn   = get_connection()
#         cursor = conn.cursor()
#         cursor.execute("""
#             SELECT club_id FROM ClubFollowers WHERE student_id=?
#         """, (student_id,))
#         ids = [row[0] for row in cursor.fetchall()]
#         conn.close()
#         return jsonify(ids)
#     except Exception as e:
#         return jsonify({"error": str(e)}), 500

@app.route("/api/clubs/following/<student_id>")
def get_following(student_id):
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT club_id 
            FROM ClubFollowers 
            WHERE student_id=?
        """, (student_id,))

        rows = cursor.fetchall()
        conn.close()

        return jsonify([row[0] for row in rows])

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ================= NOTIFICATIONS =================

@app.route("/api/notifications/<student_id>")
def get_notifications(student_id):
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, message, read_status, sent_time
            FROM Notifications
            WHERE student_id = ?
            ORDER BY sent_time DESC
        """, (student_id,))
        rows    = cursor.fetchall()
        columns = [col[0] for col in cursor.description]
        conn.close()
        return jsonify([dict(zip(columns, row)) for row in rows])
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/notifications/<int:notif_id>/read", methods=["PUT"])
def mark_notification_read(notif_id):
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE Notifications SET read_status='read' WHERE id=?
        """, (notif_id,))
        conn.commit()
        conn.close()
        return jsonify({"status": "read"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/notifications/read-all/<student_id>", methods=["PUT"])
def mark_all_read(student_id):
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE Notifications SET read_status='read'
            WHERE student_id=? AND read_status='unread'
        """, (student_id,))
        conn.commit()
        conn.close()
        return jsonify({"status": "all_read"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ================= EVENT REGISTRATION =================

@app.route("/api/event-register", methods=["POST"])
def register_event():
    data = request.json
    student_id = data.get("student_id")
    event_id = data.get("event_id")

    if not student_id or not event_id:
        return jsonify({"error": "Missing student_id or event_id"}), 400

    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Check if already registered
        cursor.execute("""
            SELECT 1 FROM Registrations WHERE student_id = ? AND event_id = ?
        """, (student_id, event_id))
        if cursor.fetchone():
            conn.close()
            return jsonify({"error": "Already registered for this event"}), 409

        # Insert registration
        cursor.execute("""
            INSERT INTO Registrations (student_id, event_id, date)
            VALUES (?, ?, GETDATE())
        """, (student_id, event_id))

        # Get event + club info for notification
        cursor.execute("""
            SELECT e.title, c.name
            FROM ClubFuse.dbo.Events e JOIN ClubFuse.dbo.Clubs c ON e.club_id = c.club_id
            WHERE e.event_id = ?
        """, (event_id,))
        meta = cursor.fetchone()
        event_title = meta[0] if meta else "an event"
        club_name = meta[1] if meta else ""

        # Notify the student
        _insert_notification(cursor, student_id,
            f"You have successfully registered for '{event_title}' by {club_name}!")

        conn.commit()
        conn.close()
        return jsonify({"status": "registered"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/registrations/<student_id>")
def get_registrations(student_id):
    """Return list of event_ids the student has registered for."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT event_id FROM Registrations WHERE student_id = ?
        """, (student_id,))
        ids = [row[0] for row in cursor.fetchall()]
        conn.close()
        return jsonify(ids)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ================= ACHIEVEMENTS =================

@app.route("/api/achievements/<student_id>")
def get_achievements(student_id):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT c.certificate_id, c.issued_date, c.certificate_url,
                   e.title AS event_title, cl.name AS club_name
            FROM Certificates c
            JOIN Events e ON c.event_id = e.event_id
            JOIN ClubFuse.dbo.Clubs cl ON e.club_id = cl.club_id
            WHERE c.student_id = ?
            ORDER BY c.issued_date DESC
        """, (student_id,))
        rows = cursor.fetchall()
        conn.close()
        return jsonify([{
            "certificate_id": r[0],
            "issued_date": str(r[1]) if r[1] else "",
            "certificate_url": r[2] or "",
            "event_title": r[3],
            "club_name": r[4]
        } for r in rows])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    socketio.run(app, debug=True)