import sqlite3
import os


DB_PATH = os.path.abspath("emma_v2.db")


def create_appointments_v2():

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    # --------------------------------------------------
    # New Appointment Table
    # --------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS appointments_v2 (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            appointment_id TEXT UNIQUE NOT NULL,

            business_id TEXT NOT NULL,

            client_id TEXT NOT NULL,

            service_id TEXT NOT NULL,

            staff_id TEXT NULL,

            appointment_date TEXT NOT NULL,

            start_time TEXT NOT NULL,

            end_time TEXT NOT NULL,

            duration INTEGER NOT NULL,

            status_id INTEGER NOT NULL DEFAULT 1,

            source TEXT DEFAULT 'manual',

            notes TEXT,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

        )
    """)

    conn.commit()

    # --------------------------------------------------
    # Verify table
    # --------------------------------------------------

    cursor.execute("""
        PRAGMA table_info(appointments_v2)
    """)

    columns = cursor.fetchall()

    print()
    print("=" * 60)
    print("EMMA V2 APPOINTMENT TABLE")
    print("=" * 60)

    for column in columns:
        print(
            f"{column[1]:20} "
            f"{column[2]:10} "
            f"NOT NULL={column[3]}"
        )

    print("=" * 60)
    print("appointments_v2 created successfully.")
    print("=" * 60)

    conn.close()


if __name__ == "__main__":
    create_appointments_v2()    