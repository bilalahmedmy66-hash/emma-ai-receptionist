import sqlite3
import os


DB_PATH = os.path.abspath("emma_v2.db")


def initialize_database():

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    # ===========================
    # Businesses
    # ===========================

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS businesses(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        business_id TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        email TEXT,
        phone TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # ===========================
    # Clients
    # ===========================

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS clients(
        id INTEGER PRIMARY KEY AUTOINCREMENT,

        client_id TEXT UNIQUE NOT NULL,

        business_id TEXT NOT NULL,

        full_name TEXT NOT NULL,

        phone TEXT,

        email TEXT,

        address TEXT,

        notes TEXT,

        active INTEGER DEFAULT 1,

        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

        FOREIGN KEY(business_id)
        REFERENCES businesses(business_id)
    )
    """)

    # ===========================
    # Staff
    # ===========================

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS staff(
        id INTEGER PRIMARY KEY AUTOINCREMENT,

        staff_id TEXT UNIQUE NOT NULL,

        business_id TEXT NOT NULL,

        name TEXT NOT NULL,

        email TEXT,

        phone TEXT,

        role TEXT,

        active INTEGER DEFAULT 1,

        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

        FOREIGN KEY(business_id)
        REFERENCES businesses(business_id)
    )
    """)

    # ===========================
    # Services
    # ===========================

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS services(
        id INTEGER PRIMARY KEY AUTOINCREMENT,

        service_id TEXT UNIQUE NOT NULL,

        business_id TEXT NOT NULL,

        name TEXT NOT NULL,

        price REAL,

        duration INTEGER,

        description TEXT,

        active INTEGER DEFAULT 1,

        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

        FOREIGN KEY(business_id)
        REFERENCES businesses(business_id)
    )
    """)

    # ===========================
    # Staff Services
    # ===========================

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS staff_services(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        business_id TEXT NOT NULL,
        staff_id TEXT NOT NULL,
        service_id TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(business_id, staff_id, service_id),
        FOREIGN KEY(business_id) REFERENCES businesses(business_id) ON DELETE CASCADE,
        FOREIGN KEY(staff_id) REFERENCES staff(staff_id) ON DELETE CASCADE,
        FOREIGN KEY(service_id) REFERENCES services(service_id) ON DELETE CASCADE
    )
    """)

    # ===========================
    # Appointment Status
    # ===========================

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS appointment_status(
        id INTEGER PRIMARY KEY,

        status_name TEXT NOT NULL
    )
    """)

    # ===========================
    # Default Appointment Statuses
    # ===========================

    statuses = [
        (1, "Pending"),
        (2, "Confirmed"),
        (3, "Checked In"),
        (4, "In Progress"),
        (5, "Completed"),
        (6, "Cancelled"),
        (7, "No Show"),
        (8, "Rescheduled")
    ]

    cursor.executemany(
        """
        INSERT OR IGNORE INTO appointment_status
        (id, status_name)
        VALUES (?, ?)
        """,
        statuses
    )

    # ===========================
    # Appointments V2
    # ===========================

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS appointments_v2(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        appointment_id TEXT UNIQUE NOT NULL,

        business_id TEXT NOT NULL,

        client_id TEXT NOT NULL,

        service_id TEXT NOT NULL,

        staff_id TEXT,

        appointment_date TEXT NOT NULL,

        start_time TEXT NOT NULL,

        end_time TEXT NOT NULL,

        duration INTEGER NOT NULL,

        status_id INTEGER NOT NULL DEFAULT 1,

        source TEXT DEFAULT 'manual',

        notes TEXT,

        reminder_sent INTEGER DEFAULT 0,

        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

        FOREIGN KEY(business_id)
        REFERENCES businesses(business_id),

        FOREIGN KEY(client_id)
        REFERENCES clients(client_id),

        FOREIGN KEY(service_id)
        REFERENCES services(service_id),

        FOREIGN KEY(staff_id)
        REFERENCES staff(staff_id),

        FOREIGN KEY(status_id)
        REFERENCES appointment_status(id)

    )
    """)

    # ===========================
    # Finance
    # ===========================

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS payments(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        payment_id TEXT UNIQUE,
        business_id TEXT NOT NULL,
        client_id TEXT,
        amount REAL NOT NULL DEFAULT 0,
        payment_method TEXT,
        payment_status TEXT DEFAULT 'Paid',
        payment_date TEXT,
        notes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS invoices(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        invoice_id TEXT UNIQUE,
        business_id TEXT NOT NULL,
        client_id TEXT,
        amount REAL NOT NULL DEFAULT 0,
        invoice_status TEXT DEFAULT 'Pending',
        issue_date TEXT,
        due_date TEXT,
        notes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS revenue(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        business_id TEXT NOT NULL,
        amount REAL NOT NULL DEFAULT 0,
        source TEXT,
        reference_id TEXT,
        revenue_date TEXT,
        notes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Seed the demo workspace expected by the routers.
    cursor.execute("""
    INSERT OR IGNORE INTO businesses(business_id, name)
    VALUES('demo-business', 'Emma Demo')
    """)

    # ===========================
    # Indexes
    # ===========================

    cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_appointments_v2_business
    ON appointments_v2(business_id)
    """)

    cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_appointments_v2_date
    ON appointments_v2(appointment_date)
    """)

    cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_services_business
    ON services(business_id)
    """)

    cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_staff_business
    ON staff(business_id)
    """)

    cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_clients_business
    ON clients(business_id)
    """)

    # Backfill columns for databases created by older Emma V2 builds.
    for table, column, definition in [
        ("staff", "services", "TEXT"),
        ("staff", "start_time", "TEXT DEFAULT '09:00'"),
        ("staff", "end_time", "TEXT DEFAULT '18:00'"),
        ("staff", "updated_at", "TIMESTAMP"),
        ("services", "updated_at", "TIMESTAMP"),
    ]:
        columns = {row[1] for row in cursor.execute(f"PRAGMA table_info({table})").fetchall()}
        if column not in columns:
            cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")

    conn.commit()

    conn.close()

    print("Emma V2 database initialized successfully.")
    print("Database:", DB_PATH)


# ===========================
# Allow this file to be run directly
# ===========================

if __name__ == "__main__":
    initialize_database()