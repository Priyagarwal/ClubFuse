import pyodbc

conn = pyodbc.connect('DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost\\SQLEXPRESS;DATABASE=ClubFuse;Trusted_Connection=yes;')
c = conn.cursor()

c.execute("UPDATE Events SET date = DATEADD(month, 3, date)")
conn.commit()
print("Success updated event dates")
conn.close()
