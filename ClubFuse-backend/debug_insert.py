import pyodbc
conn = pyodbc.connect('DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost\\SQLEXPRESS;DATABASE=ClubFuse;Trusted_Connection=yes;')
c = conn.cursor()

c.execute("SELECT student_id FROM Student")
students = [r[0] for r in c.fetchall()]

s = students[0] if students else "neelamsharma@banasthali.in"
print(f"Testing insert for: {s}")

try:
    c.execute("INSERT INTO Certificates (student_id, event_id, certificate_url, issued_date) VALUES (?, 2, 'hackathon_cert_2026.pdf', GETDATE())", (s,))
    conn.commit()
    print("Success")
except Exception as e:
    print("Error:", e)
conn.close()
