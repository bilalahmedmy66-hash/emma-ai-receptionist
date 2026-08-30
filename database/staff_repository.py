import uuid

from database.base_repository import BaseRepository
from database.db import get_connection


class StaffRepository(BaseRepository):

    def __init__(self):
        super().__init__("staff")
    # ==========================================================
    # CREATE STAFF
    # ==========================================================

    def create(
        self,
        business_id,
        name,
        role,
        services,
        start_time,
        end_time
    ):

        cursor = self.conn.cursor()

        staff_id = str(uuid.uuid4())

        # Create staff member
        cursor.execute(
            """
            INSERT INTO staff(
                business_id,
                staff_id,
                name,
                role,
                start_time,
                end_time,
                active
            )
            VALUES(?,?,?,?,?,?,1)
            """,
            (
                business_id,
                staff_id,
                name,
                role,
                start_time,
                end_time
            )
        )

        # ------------------------------------------------------
        # Assign services
        # ------------------------------------------------------

        if services:

            service_names = [
                service.strip()
                for service in services.split(",")
                if service.strip()
            ]

            for service_name in service_names:

                cursor.execute(
                    """
                    SELECT service_id
                    FROM services
                    WHERE business_id = ?
                    AND LOWER(name) = LOWER(?)
                    AND active = 1
                    LIMIT 1
                    """,
                    (
                        business_id,
                        service_name
                    )
                )

                service = cursor.fetchone()

                if service:

                    cursor.execute(
                        """
                        INSERT OR IGNORE INTO staff_services(
                            business_id,
                            staff_id,
                            service_id
                        )
                        VALUES(?,?,?)
                        """,
                        (
                            business_id,
                            staff_id,
                            service["service_id"]
                        )
                    )

        self.conn.commit()

        return staff_id

    # ==========================================================
    # GET ALL STAFF
    # ==========================================================

    def get_by_business(self, business_id):

        cursor = self.conn.cursor()

        # Get staff
        cursor.execute(
            """
            SELECT *
            FROM staff
            WHERE business_id = ?
            AND active = 1
            ORDER BY name
            """,
            (business_id,)
        )

        staff_members = [
            dict(row)
            for row in cursor.fetchall()
        ]

        # ------------------------------------------------------
        # Get services for every staff member
        # ------------------------------------------------------

        for member in staff_members:

            cursor.execute(
                """
                SELECT services.name
                FROM staff_services
                JOIN services
                    ON services.service_id = staff_services.service_id
                WHERE staff_services.staff_id = ?
                AND staff_services.business_id = ?
                AND services.active = 1
                ORDER BY services.name
                """,
                (
                    member["staff_id"],
                    business_id
                )
            )

            service_rows = cursor.fetchall()

            member["services"] = ", ".join(
                row["name"]
                for row in service_rows
            )

        return staff_members

    # ==========================================================
    # GET ONE STAFF MEMBER
    # ==========================================================

    def get_by_id(
        self,
        staff_id,
        business_id
    ):

        cursor = self.conn.cursor()

        cursor.execute(
            """
            SELECT *
            FROM staff
            WHERE staff_id = ?
            AND business_id = ?
            AND active = 1
            """,
            (
                staff_id,
                business_id
            )
        )

        row = cursor.fetchone()

        if not row:
            return None

        staff = dict(row)

        # Get assigned services
        cursor.execute(
            """
            SELECT services.name
            FROM staff_services
            JOIN services
                ON services.service_id = staff_services.service_id
            WHERE staff_services.staff_id = ?
            AND staff_services.business_id = ?
            AND services.active = 1
            ORDER BY services.name
            """,
            (
                staff_id,
                business_id
            )
        )

        service_rows = cursor.fetchall()

        staff["services"] = ", ".join(
            row["name"]
            for row in service_rows
        )

        return staff

    # ==========================================================
    # UPDATE STAFF
    # ==========================================================

    def update(
        self,
        staff_id,
        business_id,
        name,
        role,
        services,
        start_time,
        end_time
    ):

        cursor = self.conn.cursor()

        # Update staff information
        cursor.execute(
            """
            UPDATE staff
            SET
                name = ?,
                role = ?,
                start_time = ?,
                end_time = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE staff_id = ?
            AND business_id = ?
            """,
            (
                name,
                role,
                start_time,
                end_time,
                staff_id,
                business_id
            )
        )

        # Remove old service assignments
        cursor.execute(
            """
            DELETE FROM staff_services
            WHERE staff_id = ?
            AND business_id = ?
            """,
            (
                staff_id,
                business_id
            )
        )

        # Add new services
        if services:

            service_names = [
                service.strip()
                for service in services.split(",")
                if service.strip()
            ]

            for service_name in service_names:

                cursor.execute(
                    """
                    SELECT service_id
                    FROM services
                    WHERE business_id = ?
                    AND LOWER(name) = LOWER(?)
                    AND active = 1
                    LIMIT 1
                    """,
                    (
                        business_id,
                        service_name
                    )
                )

                service = cursor.fetchone()

                if service:

                    cursor.execute(
                        """
                        INSERT OR IGNORE INTO staff_services(
                            business_id,
                            staff_id,
                            service_id
                        )
                        VALUES(?,?,?)
                        """,
                        (
                            business_id,
                            staff_id,
                            service["service_id"]
                        )
                    )

        self.conn.commit()

    # ==========================================================
    # DELETE STAFF
    # ==========================================================

    def delete(
        self,
        staff_id,
        business_id
    ):

        cursor = self.conn.cursor()

        # Remove service relationships
        cursor.execute(
            """
            DELETE FROM staff_services
            WHERE staff_id = ?
            AND business_id = ?
            """,
            (
                staff_id,
                business_id
            )
        )

        # Soft delete staff
        cursor.execute(
            """
            UPDATE staff
            SET
                active = 0,
                updated_at = CURRENT_TIMESTAMP
            WHERE staff_id = ?
            AND business_id = ?
            """,
            (
                staff_id,
                business_id
            )
        )

        self.conn.commit()