import pyodbc
conn = pyodbc.connect('DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost\\SQLEXPRESS;DATABASE=ClubFuse;Trusted_Connection=yes;')
c = conn.cursor()
c.execute("SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_TYPE='BASE TABLE'")
tables = [r[0] for r in c.fetchall()]

try:
    c.execute("SELECT * FROM Registration")
    print("Found Registration")
except:
    pass

try:
    c.execute("SELECT * FROM student_master")
    print("Found student_master")
except:
    pass

for t in tables:
    if "user" in t.lower() or "student" in t.lower() or "login" in t.lower():
        print(f"Potential user table: {t}")

conn.close()
