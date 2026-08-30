import sqlite3
import os


DB_PATH = os.path.abspath("emma_v2.db")


def seed_database():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    business_id = "demo-business"

    cursor.execute(
        """
        INSERT OR IGNORE INTO businesses (
            business_id,
            name,
            email,
            phone
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            business_id,
            "Emma Demo Business",
            "demo@emma.ai",
            "+91 9999999999"
        )
    )

    conn.commit()
    conn.close()

    print("Demo business created successfully.")


if __name__ == "__main__":
    seed_database()