import pyodbc
conn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=ClubFuse;"
    "Trusted_Connection=yes;"
)
c = conn.cursor()

# Insert demo certificates for students who have registrations
demo_certs = [
    ("BTBTC23142", 2, "cert_hackathon_2026.pdf", "2026-02-05"),
    ("BTBTC23275", 2, "cert_hackathon_2026.pdf", "2026-02-05"),
    ("BTBTC23304", 5, "cert_hack_horizon.pdf", "2026-01-28"),
    ("BTBTC23309", 5, "cert_hack_horizon.pdf", "2026-01-28"),
    ("S12345", 2, "cert_hackathon_2026.pdf", "2026-02-05"),
    ("S12345", 4, "cert_iot_workshop.pdf", "2026-01-30"),
]

inserted = 0
for sid, eid, url, dt in demo_certs:
    try:
        c.execute("""
            INSERT INTO Certificates (student_id, event_id, certificate_url, issued_date)
            VALUES (?, ?, ?, ?)
        """, (sid, eid, url, dt))
        inserted += 1
    except Exception as e:
        print(f"  Skip {sid}/{eid}: {e}")

conn.commit()
print(f"Inserted {inserted} demo certificates")

# Verify
c.execute("SELECT student_id, event_id, certificate_url, issued_date FROM Certificates")
for r in c.fetchall():
    print(f"  {r[0]}: event={r[1]}, url={r[2]}, date={r[3]}")

conn.close()
