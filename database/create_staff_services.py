import sqlite3
import os


# ==========================================================
# DATABASE PATH
# ==========================================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DB_PATH = os.path.join(
    BASE_DIR,
    "emma.db"
)

print("=" * 60)
print("Creating staff_services table")
print("Database:", DB_PATH)
print("=" * 60)


# ==========================================================
# CONNECT
# ==========================================================

conn = sqlite3.connect(DB_PATH)

cursor = conn.cursor()

# Enable foreign keys
cursor.execute("PRAGMA foreign_keys = ON")


# ==========================================================
# CREATE STAFF_SERVICES TABLE
# ==========================================================

cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS staff_services (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        business_id TEXT NOT NULL,

        staff_id TEXT NOT NULL,

        service_id TEXT NOT NULL,

        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

        UNIQUE(
            business_id,
            staff_id,
            service_id
        ),

        FOREIGN KEY (business_id)
            REFERENCES businesses(business_id)
            ON DELETE CASCADE,

        FOREIGN KEY (staff_id)
            REFERENCES staff(staff_id)
            ON DELETE CASCADE,

        FOREIGN KEY (service_id)
            REFERENCES services(service_id)
            ON DELETE CASCADE

    )
    """
)


# ==========================================================
# CREATE INDEXES
# ==========================================================

cursor.execute(
    """
    CREATE INDEX IF NOT EXISTS
    idx_staff_services_staff
    ON staff_services(staff_id)
    """
)

cursor.execute(
    """
    CREATE INDEX IF NOT EXISTS
    idx_staff_services_service
    ON staff_services(service_id)
    """
)

cursor.execute(
    """
    CREATE INDEX IF NOT EXISTS
    idx_staff_services_business
    ON staff_services(business_id)
    """
)


# ==========================================================
# SAVE
# ==========================================================

conn.commit()


# ==========================================================
# VERIFY
# ==========================================================

cursor.execute(
    """
    SELECT name
    FROM sqlite_master
    WHERE type='table'
    AND name='staff_services'
    """
)

result = cursor.fetchone()


if result:

    print()
    print("SUCCESS!")
    print("staff_services table has been created.")
    print()

else:

    print()
    print("ERROR!")
    print("staff_services table was NOT created.")
    print()


conn.close()

print("=" * 60)
print("Done.")
print("=" * 60)