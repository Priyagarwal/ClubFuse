import pyodbc

conn = pyodbc.connect('DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost\\SQLEXPRESS;DATABASE=ClubFuse;Trusted_Connection=yes;')
c = conn.cursor()

c.execute("SELECT TOP 1 event_id FROM Events")
event = c.fetchone()[0]

c.execute("SELECT student_id FROM Student")
students = [r[0] for r in c.fetchall()]

success = 0
for s in students:
    try:
        c.execute("INSERT INTO Certificates (student_id, event_id, certificate_url, issued_date) VALUES (?, ?, 'hackathon_cert.pdf', GETDATE())", (s, event))
        success += 1
    except Exception as e:
        print(f"Failed for {s}: {e}")

conn.commit()
print(f"Successfully inserted {success} demo certificates!")
conn.close()
