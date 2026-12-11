import pyodbc

conn = pyodbc.connect('DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost\\SQLEXPRESS;DATABASE=ClubFuse;Trusted_Connection=yes;')
c = conn.cursor()

# Check what type certificate_id is
c.execute("SELECT DATA_TYPE FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME='Certificates' AND COLUMN_NAME='certificate_id'")
col_type = c.fetchone()[0]

c.execute("SELECT MAX(certificate_id) FROM Certificates")
max_id_row = c.fetchone()
max_id = max_id_row[0] if max_id_row and max_id_row[0] is not None else 0

if isinstance(max_id, str):
    if str(max_id).isdigit():
        max_id = int(max_id)
    else:
        max_id = 0

print(f"Data type: {col_type}, Max existing ID: {max_id}")

c.execute("SELECT TOP 2 event_id FROM Events")
events = [r[0] for r in c.fetchall()]

c.execute("SELECT student_id FROM Student")
students = [r[0] for r in c.fetchall()]

success = 0
for s in set(students):
    for eid in events:
        max_id += 1
        try:
            if col_type == "int":
                c.execute("INSERT INTO Certificates (certificate_id, student_id, event_id, certificate_url, issued_date) VALUES (?, ?, ?, 'hackathon_cert_2026.pdf', GETDATE())", (max_id, s, eid))
            else:
                c.execute("INSERT INTO Certificates (certificate_id, student_id, event_id, certificate_url, issued_date) VALUES (?, ?, ?, 'hackathon_cert_2026.pdf', GETDATE())", (str(max_id), s, eid))
            success += 1
        except Exception as e:
            pass

conn.commit()
print(f"Successfully inserted {success} demo certificates!")
conn.close()
