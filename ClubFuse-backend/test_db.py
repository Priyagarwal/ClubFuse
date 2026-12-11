import os
import pyodbc

with open(".env") as f:
    for line in f:
        if "=" in line:
            k, v = line.strip().split('=', 1)
            os.environ[k] = v

def get_connection():
    driver = os.environ.get("DB_DRIVER", "ODBC Driver 17 for SQL Server")
    server = os.environ.get("DB_SERVER", "localhost")
    database = os.environ.get("DB_NAME", "ClubFuse")
    trusted = os.environ.get("DB_TRUSTED_CONNECTION", "yes").lower() in ("1", "true", "yes", "y")
    trust_cert = os.environ.get("DB_TRUST_SERVER_CERTIFICATE", "yes").lower() in ("1", "true", "yes", "y")

    parts = [
        f"DRIVER={{{driver}}};",
        f"SERVER={server};",
        f"DATABASE={database};",
    ]

    if trusted:
        parts.append("Trusted_Connection=yes;")
    else:
        user = os.environ.get("DB_USER")
        password = os.environ.get("DB_PASSWORD")
        parts.append(f"UID={user};")
        parts.append(f"PWD={password};")

    if trust_cert:
        parts.append("TrustServerCertificate=yes;")

    conn_str = "".join(parts)
    print("Connection string:", conn_str)
    return pyodbc.connect(conn_str)

try:
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT dept_id, dept_name FROM ClubFuse.dbo.Department")
    rows = c.fetchall()
    print("Success! Departments:", len(rows))
except Exception as e:
    print("ERROR:", str(e))
