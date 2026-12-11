import pyodbc
import sys
try:
    conn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost\\SQLEXPRESS;DATABASE=ClubFuse;Trusted_Connection=yes;"
    )
    c = conn.cursor()

    # Get a valid event
    c.execute("SELECT TOP 1 event_id FROM Events")
    row = c.fetchone()
    if not row:
        print("No events found!")
        sys.exit(1)
    eid = row[0]

    # Get some students
    c.execute("SELECT student_id FROM Students")
    st_rows = c.fetchall()
    sid = st_rows[0][0] if st_rows else "test_student"

    print(f"Trying to insert for student {sid} and event {eid}...")
    c.execute("""
        INSERT INTO Certificates (student_id, event_id, certificate_url, issued_date)
        VALUES (?, ?, 'cert.pdf', GETDATE())
    """, (sid, eid))
    
    conn.commit()
    print("Success!")
    
except Exception as e:
    print("FAILED:", e)
