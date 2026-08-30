from database.db import cursor


class CustomerService:

    def get_customers(self):

        cursor.execute("""
            SELECT name
            FROM customers
            ORDER BY name
        """)

        rows = cursor.fetchall()

        if not rows:
            return "No customers found."

        return "\n".join(
            f"• {row[0]}"
            for row in rows
        )