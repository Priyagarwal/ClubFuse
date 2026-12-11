import pyodbc
import sys

try:
    conn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=localhost;"
        "DATABASE=ClubFuse;"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )
    c = conn.cursor()

    # Get data
    c.execute("SELECT student_id, event_id, certificate_url, issued_date FROM Certificates")
    rows = c.fetchall()

    # Drop old
    c.execute("DROP TABLE Certificates")

    # Create new with identity
    c.execute("""
        CREATE TABLE Certificates (
            certificate_id INT IDENTITY(1,1) PRIMARY KEY,
            student_id NVARCHAR(50),
            event_id INT,
            certificate_url NVARCHAR(255),
            issued_date DATE
        )
    """)

    # Re-insert
    for row in rows:
        c.execute("""
            INSERT INTO Certificates (student_id, event_id, certificate_url, issued_date)
            VALUES (?, ?, ?, ?)
        """, (row[0], row[1], row[2], row[3]))

    conn.commit()
    print("Migration successful! Identiy constraint added.")
except pyodbc.Error as e:
    print(f"Error: {e}")
finally:
    if 'conn' in locals():
        conn.close()
