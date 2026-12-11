import sys
import os

sys.path.append(r'c:\Users\Dell\ClubFuse-backend')

from app import get_connection

conn = get_connection()
cursor = conn.cursor()

cursor.execute("SELECT 1 FROM Clubs WHERE name = ?", ("Innovocation",))
if not cursor.fetchone():
    cursor.execute("SELECT MAX(club_id) FROM Clubs")
    max_id = cursor.fetchone()[0]
    next_id = 1 if max_id is None else max_id + 1

    cursor.execute("""
        INSERT INTO Clubs (club_id, name, category, description) 
        VALUES (?, ?, ?, ?)
    """, (next_id, "Innovocation", "tech", "The central club for innovation, technological initiatives, and startup ideas."))
    conn.commit()
    print("Inserted Innovocation into Clubs.")
else:
    print("Innovocation already exists in DB.")

conn.close()
