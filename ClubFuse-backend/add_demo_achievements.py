import pyodbc

conn = pyodbc.connect('DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost\\SQLEXPRESS;DATABASE=ClubFuse;Trusted_Connection=yes;')
c = conn.cursor()

c.execute("SELECT student_id FROM Student")
students = [r[0] for r in c.fetchall()]

# Force explicit
students.append("neelamsharma@banasthali.in")

inserted = 0
for s in set(students):
    try:
        c.execute("INSERT INTO Certificates (student_id, event_id, certificate_url, issued_date) VALUES (?, 2, 'hackathon_cert_2026.pdf', GETDATE())", (s,))
        inserted += 1
    except:
        pass
    try:
        c.execute("INSERT INTO Certificates (student_id, event_id, certificate_url, issued_date) VALUES (?, 5, 'iot_workshop_cert.pdf', GETDATE())", (s,))
        inserted += 1
    except:
        pass

conn.commit()
print("Inserted", inserted, "demo achievements.")
conn.close()
