import pyodbc

conn = pyodbc.connect('DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost\\SQLEXPRESS;DATABASE=ClubFuse;Trusted_Connection=yes;')
c = conn.cursor()

c.execute("SELECT TOP 1 event_id FROM Events")
eid = c.fetchone()[0]

c.execute("SELECT TOP 1 student_id FROM Student")
sid = c.fetchone()[0]

print(f"Testing SID={sid}, EID={eid}")

try:
    c.execute("INSERT INTO Certificates (student_id, event_id, certificate_url, issued_date) VALUES (?, ?, 'demo.pdf', GETDATE())", (sid, eid))
    conn.commit()
    print("SUCCESS!")
except Exception as e:
    import traceback
    traceback.print_exc()
    with open("error.log", "w") as f:
        f.write(str(e))

conn.close()
