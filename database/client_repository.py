import uuid

from database.base_repository import BaseRepository
from database.db import get_connection


class ClientRepository(BaseRepository):

    def __init__(self):
        super().__init__("clients")
    # ---------------------------------------
    # Create Client
    # ---------------------------------------

    def create(
        self,
        business_id,
        full_name,
        phone,
        email,
        address="",
        notes=""
    ):

        cursor = self.conn.cursor()

        client_id = str(uuid.uuid4())

        cursor.execute(
            """
            INSERT INTO clients(
                business_id,
                client_id,
                full_name,
                phone,
                email,
                address,
                notes
            )
            VALUES(?,?,?,?,?,?,?)
            """,
            (
                business_id,
                client_id,
                full_name,
                phone,
                email,
                address,
                notes
            )
        )

        self.conn.commit()

        return client_id

    # ---------------------------------------
    # Get All Clients
    # ---------------------------------------

    def get_by_business(self, business_id):

        cursor = self.conn.cursor()

        cursor.execute(
            """
            SELECT *
            FROM clients
            WHERE business_id = ?
            AND active = 1
            ORDER BY full_name
            """,
            (business_id,)
        )

        return [dict(row) for row in cursor.fetchall()]

    # ---------------------------------------
    # Get One Client
    # ---------------------------------------

    def get_by_client_id(
        self,
        client_id,
        business_id
    ):

        cursor = self.conn.cursor()

        cursor.execute(
            """
            SELECT *
            FROM clients
            WHERE
                client_id = ?
            AND
                business_id = ?
            AND
                active = 1
            """,
            (
                client_id,
                business_id
            )
        )

        row = cursor.fetchone()

        if row:
            return dict(row)

        return None

    # ---------------------------------------
    # Update Client
    # ---------------------------------------

    def update(
        self,
        client_id,
        business_id,
        full_name,
        phone,
        email,
        address="",
        notes=""
    ):

        cursor = self.conn.cursor()

        cursor.execute(
            """
            UPDATE clients
            SET
                full_name = ?,
                phone = ?,
                email = ?,
                address = ?,
                notes = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE
                client_id = ?
            AND
                business_id = ?
            """,
            (
                full_name,
                phone,
                email,
                address,
                notes,
                client_id,
                business_id
            )
        )

        self.conn.commit()

    # ---------------------------------------
    # Soft Delete Client
    # ---------------------------------------

    def delete(
        self,
        client_id,
        business_id
    ):

        cursor = self.conn.cursor()

        cursor.execute(
            """
            UPDATE clients
            SET
                active = 0,
                updated_at = CURRENT_TIMESTAMP
            WHERE
                client_id = ?
            AND
                business_id = ?
            """,
            (
                client_id,
                business_id
            )
        )

        self.conn.commit()