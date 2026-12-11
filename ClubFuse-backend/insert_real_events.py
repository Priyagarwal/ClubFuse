import pyodbc

conn = pyodbc.connect('DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost\\SQLEXPRESS;DATABASE=ClubFuse;Trusted_Connection=yes;')
c = conn.cursor()

c.execute("SELECT TOP 2 event_id FROM Events")
events = [r[0] for r in c.fetchall()]

c.execute("SELECT student_id FROM Student")
students = [r[0] for r in c.fetchall()]

students.append("neelamsharma@banasthali.in")
students.append("neelam")

success = 0
for s in set(students):
    for eid in events:
        try:
            c.execute("INSERT INTO Certificates (student_id, event_id, certificate_url, issued_date) VALUES (?, ?, 'demo_achievement_cert.pdf', GETDATE())", (s, eid))
            success += 1
        except Exception as e:
            pass

conn.commit()
print("Success inserted", success)
conn.close()
