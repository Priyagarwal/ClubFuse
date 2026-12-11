import pyodbc
conn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost\\SQLEXPRESS;DATABASE=ClubFuse;Trusted_Connection=yes;"
)
c = conn.cursor()

c.execute("SELECT DISTINCT student_id FROM Registrations")
users = [r[0] for r in c.fetchall()]

# Also specifically add an entry for her known email id if it doesn't exist
users.append("neelamsharma@banasthali.in")
users.append("neelam")

for u in set(users):
    try:
        c.execute("INSERT INTO Certificates (student_id, event_id, certificate_url, issued_date) VALUES (?, 2, 'hackathon_cert_2026.pdf', GETDATE())", (u,))
        c.execute("INSERT INTO Certificates (student_id, event_id, certificate_url, issued_date) VALUES (?, 5, 'iot_workshop_cert.pdf', GETDATE())", (u,))
    except Exception as e:
        pass

conn.commit()
conn.close()
