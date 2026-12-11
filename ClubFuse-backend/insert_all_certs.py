import pyodbc
conn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost\\SQLEXPRESS;"
    "DATABASE=ClubFuse;"
    "Trusted_Connection=yes;"
)
c = conn.cursor()

c.execute("SELECT student_id FROM Students")
all_students = [r[0] for r in c.fetchall()]

c.execute("SELECT event_id FROM Events")
events = [r[0] for r in c.fetchall()]
demo_event = events[0] if events else 1

inserted = 0
for sid in all_students:
    try:
        c.execute("""
            INSERT INTO Certificates (student_id, event_id, certificate_url, issued_date)
            VALUES (?, ?, ?, GETDATE())
        """, (sid, demo_event, "demo_certificate.pdf"))
        inserted += 1
    except Exception as e:
        pass

conn.commit()
print(f"Inserted {inserted} demo certificates for all students")
conn.close()
