import uuid

from database.base_repository import BaseRepository
from database.db import get_connection


class AppointmentRepository(BaseRepository):

    def __init__(self):
        # IMPORTANT:
        # The actual database table is appointments_v2
        super().__init__("appointments_v2")
    # ==================================================
    # CREATE APPOINTMENT
    # ==================================================

    def create(
        self,
        business_id,
        client_id,
        service_id,
        staff_id,
        appointment_date,
        start_time,
        end_time,
        duration,
        status_id=1,
        source="manual",
        notes=""
    ):

        cursor = self.conn.cursor()

        appointment_id = str(uuid.uuid4())

        cursor.execute(
            """
            INSERT INTO appointments_v2(
                business_id,
                appointment_id,
                client_id,
                service_id,
                staff_id,
                appointment_date,
                start_time,
                end_time,
                duration,
                status_id,
                source,
                notes
            )
            VALUES(
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
            )
            """,
            (
                business_id,
                appointment_id,
                client_id,
                service_id,
                staff_id,
                appointment_date,
                start_time,
                end_time,
                duration,
                status_id,
                source,
                notes
            )
        )

        self.conn.commit()

        return appointment_id


    # ==================================================
    # GET ALL APPOINTMENTS
    # ==================================================

    def get_by_business(self, business_id):

        cursor = self.conn.cursor()

        cursor.execute(
            """
            SELECT

                a.*,

                c.full_name AS client_name,

                s.name AS service_name,

                st.name AS staff_name,

                aps.status_name AS status_name

            FROM appointments_v2 a

            LEFT JOIN clients c
                ON c.client_id = a.client_id

            LEFT JOIN services s
                ON s.service_id = a.service_id

            LEFT JOIN staff st
                ON st.staff_id = a.staff_id

            LEFT JOIN appointment_status aps
                ON aps.id = a.status_id

            WHERE a.business_id = ?

            ORDER BY
                a.appointment_date DESC,
                a.start_time ASC
            """,
            (business_id,)
        )

        rows = cursor.fetchall()

        return [
            dict(row)
            for row in rows
        ]


    # ==================================================
    # GET ONE APPOINTMENT
    # ==================================================

    def get_by_id(
        self,
        appointment_id,
        business_id
    ):

        cursor = self.conn.cursor()

        cursor.execute(
            """
            SELECT

                a.*,

                c.full_name AS client_name,

                s.name AS service_name,

                st.name AS staff_name,

                aps.status_name AS status_name

            FROM appointments_v2 a

            LEFT JOIN clients c
                ON c.client_id = a.client_id

            LEFT JOIN services s
                ON s.service_id = a.service_id

            LEFT JOIN staff st
                ON st.staff_id = a.staff_id

            LEFT JOIN appointment_status aps
                ON aps.id = a.status_id

            WHERE a.appointment_id = ?

            AND a.business_id = ?
            """,
            (
                appointment_id,
                business_id
            )
        )

        row = cursor.fetchone()

        if row:
            return dict(row)

        return None



    # ==================================================
    # UPDATE SCHEDULE
    # ==================================================
    def update_schedule(self, appointment_id, business_id, appointment_date, start_time, end_time, staff_id=None):
        cursor = self.conn.cursor()
        if staff_id is None:
            cursor.execute(
                """UPDATE appointments_v2
                   SET appointment_date=?, start_time=?, end_time=?, updated_at=CURRENT_TIMESTAMP
                 WHERE appointment_id=? AND business_id=?""",
                (appointment_date, start_time, end_time, appointment_id, business_id)
            )
        else:
            cursor.execute(
                """UPDATE appointments_v2
                   SET appointment_date=?, start_time=?, end_time=?, staff_id=?, updated_at=CURRENT_TIMESTAMP
                 WHERE appointment_id=? AND business_id=?""",
                (appointment_date, start_time, end_time, staff_id, appointment_id, business_id)
            )
        self.conn.commit()
        return cursor.rowcount

    # ==================================================
    # UPDATE STATUS
    # ==================================================

    def update_status(
        self,
        appointment_id,
        business_id,
        status_id
    ):

        cursor = self.conn.cursor()

        cursor.execute(
            """
            UPDATE appointments_v2

            SET

                status_id = ?,

                updated_at = CURRENT_TIMESTAMP

            WHERE appointment_id = ?

            AND business_id = ?
            """,
            (
                status_id,
                appointment_id,
                business_id
            )
        )

        self.conn.commit()

        rows_updated = cursor.rowcount

        print("====================================")
        print("APPOINTMENT STATUS DATABASE UPDATE")
        print("Appointment ID:", appointment_id)
        print("Status ID:", status_id)
        print("Rows Updated:", rows_updated)
        print("====================================")

        return rows_updated


    # ==================================================
    # ASSIGN STAFF
    # ==================================================

    def assign_staff(
        self,
        appointment_id,
        business_id,
        staff_id
    ):

        cursor = self.conn.cursor()

        cursor.execute(
            """
            UPDATE appointments_v2

            SET

                staff_id = ?,

                updated_at = CURRENT_TIMESTAMP

            WHERE appointment_id = ?

            AND business_id = ?
            """,
            (
                staff_id,
                appointment_id,
                business_id
            )
        )

        self.conn.commit()

        return cursor.rowcount


    # ==================================================
    # CHECK STAFF CONFLICT
    # ==================================================

    def has_conflict(
        self,
        business_id,
        staff_id,
        appointment_date,
        start_time,
        end_time,
        exclude_appointment_id=None
    ):

        if not staff_id or staff_id == "unassigned":
            return False

        cursor = self.conn.cursor()

        cursor.execute(
            """
            SELECT appointment_id

            FROM appointments_v2

            WHERE business_id = ?

            AND staff_id = ?

            AND appointment_date = ?

            AND status_id NOT IN (6, 7)

            AND start_time < ?

            AND end_time > ?

            AND (? IS NULL OR appointment_id != ?)

            LIMIT 1
            """,
            (
                business_id,
                staff_id,
                appointment_date,
                end_time,
                start_time,
                exclude_appointment_id,
                exclude_appointment_id
            )
        )

        row = cursor.fetchone()

        return row is not None