import sqlite3
import os


DB_PATH = os.path.abspath("emma_v2.db")

print("Database:", DB_PATH)

conn = sqlite3.connect(DB_PATH)

cursor = conn.cursor()


# ==========================================================
# FIX STAFF TABLE
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS staff(
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    staff_id TEXT UNIQUE NOT NULL,

    business_id TEXT NOT NULL,

    name TEXT NOT NULL,

    email TEXT,

    phone TEXT,

    role TEXT,

    services TEXT,

    start_time TEXT,

    end_time TEXT,

    active INTEGER DEFAULT 1,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")


# ==========================================================
# ADD MISSING STAFF COLUMNS
# ==========================================================

cursor.execute("PRAGMA table_info(staff)")

staff_columns = [
    column[1]
    for column in cursor.fetchall()
]

print("Existing staff columns:")
print(staff_columns)


if "services" not in staff_columns:

    print("Adding services column...")

    cursor.execute("""
        ALTER TABLE staff
        ADD COLUMN services TEXT
    """)


if "start_time" not in staff_columns:

    print("Adding start_time column...")

    cursor.execute("""
        ALTER TABLE staff
        ADD COLUMN start_time TEXT
    """)


if "end_time" not in staff_columns:

    print("Adding end_time column...")

    cursor.execute("""
        ALTER TABLE staff
        ADD COLUMN end_time TEXT
    """)


# ==========================================================
# CREATE STAFF SERVICES TABLE
# ==========================================================

print("Checking staff_services table...")

cursor.execute("""
CREATE TABLE IF NOT EXISTS staff_services(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    business_id TEXT NOT NULL,

    staff_id TEXT NOT NULL,

    service_id TEXT NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

)
""")


# ==========================================================
# VERIFY STAFF SERVICES
# ==========================================================

cursor.execute("""
PRAGMA table_info(staff_services)
""")

staff_services_columns = [
    column[1]
    for column in cursor.fetchall()
]

print()
print("staff_services columns:")
print(staff_services_columns)


# ==========================================================
# SAVE
# ==========================================================

conn.commit()

conn.close()


print()
print("==========================================")
print("DATABASE FIX COMPLETED SUCCESSFULLY")
print("==========================================")