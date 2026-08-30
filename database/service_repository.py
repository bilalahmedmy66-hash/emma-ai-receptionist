import uuid

from database.base_repository import BaseRepository
from database.db import get_connection


class ServiceRepository(BaseRepository):

    def __init__(self):
        super().__init__("services")
    # ---------------------------------------
    # Create Service
    # ---------------------------------------

    def create(
        self,
        business_id,
        name,
        price,
        duration,
        description=""
    ):

        cursor = self.conn.cursor()

        service_id = str(uuid.uuid4())

        cursor.execute(
            """
            INSERT INTO services(
                business_id,
                service_id,
                name,
                description,
                duration,
                price
            )
            VALUES(?,?,?,?,?,?)
            """,
            (
                business_id,
                service_id,
                name,
                description,
                duration,
                price
            )
        )

        self.conn.commit()

        return service_id

    # ---------------------------------------
    # Get All Services
    # ---------------------------------------

    def get_by_business(self, business_id):

        cursor = self.conn.cursor()

        cursor.execute(
            """
            SELECT *
            FROM services
            WHERE business_id = ?
            AND active = 1
            ORDER BY name
            """,
            (business_id,)
        )

        return [dict(row) for row in cursor.fetchall()]

    # ---------------------------------------
    # Get One Service
    # ---------------------------------------

    def get_by_service_id(
        self,
        service_id,
        business_id
    ):

        cursor = self.conn.cursor()

        cursor.execute(
            """
            SELECT *
            FROM services
            WHERE
                service_id = ?
            AND
                business_id = ?
            AND
                active = 1
            """,
            (
                service_id,
                business_id
            )
        )

        row = cursor.fetchone()

        if row:
            return dict(row)

        return None

    # ---------------------------------------
    # Get Service By Name
    # ---------------------------------------

    def get_by_name(
        self,
        business_id,
        name
    ):

        cursor = self.conn.cursor()

        cursor.execute(
            """
            SELECT *
            FROM services
            WHERE
                business_id = ?
            AND
                LOWER(name) = LOWER(?)
            AND
                active = 1
            """,
            (
                business_id,
                name
            )
        )

        row = cursor.fetchone()

        if row:
            return dict(row)

        return None

    # ---------------------------------------
    # Update Service
    # ---------------------------------------

    def update(
        self,
        service_id,
        business_id,
        name,
        price,
        duration,
        description
    ):

        cursor = self.conn.cursor()

        cursor.execute(
            """
            UPDATE services
            SET
                name = ?,
                description = ?,
                duration = ?,
                price = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE
                service_id = ?
            AND
                business_id = ?
            """,
            (
                name,
                description,
                duration,
                price,
                service_id,
                business_id
            )
        )

        self.conn.commit()

    # ---------------------------------------
    # Soft Delete
    # ---------------------------------------

    def delete(
        self,
        service_id,
        business_id
    ):

        cursor = self.conn.cursor()

        cursor.execute(
            """
            UPDATE services
            SET
                active = 0,
                updated_at = CURRENT_TIMESTAMP
            WHERE
                service_id = ?
            AND
                business_id = ?
            """,
            (
                service_id,
                business_id
            )
        )

        self.conn.commit()