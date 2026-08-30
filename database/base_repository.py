from database.db import get_connection


class BaseRepository:

    def __init__(self, table_name):
        self.table_name = table_name

    @property
    def conn(self):
        # Always resolve the current live SQLite connection.
        # This prevents repositories from retaining a connection that another
        # request/module has already closed.
        return get_connection()

    def get_all(self, business_id):
        cursor = self.conn.cursor()

        cursor.execute(
            f"""
            SELECT *
            FROM {self.table_name}
            WHERE business_id = ?
            AND active = 1
            ORDER BY id DESC
            """,
            (business_id,)
        )

        return [dict(row) for row in cursor.fetchall()]

    def get_by_id(self, business_id, record_id):
        cursor = self.conn.cursor()

        cursor.execute(
            f"""
            SELECT *
            FROM {self.table_name}
            WHERE business_id = ?
            AND id = ?
            AND active = 1
            """,
            (
                business_id,
                record_id
            )
        )

        row = cursor.fetchone()

        return dict(row) if row else None

    def soft_delete(self, business_id, record_id):
        cursor = self.conn.cursor()

        cursor.execute(
            f"""
            UPDATE {self.table_name}
            SET active = 0
            WHERE business_id = ?
            AND id = ?
            """,
            (
                business_id,
                record_id
            )
        )

        self.conn.commit()

    def exists(self, business_id, record_id):
        cursor = self.conn.cursor()

        cursor.execute(
            f"""
            SELECT 1
            FROM {self.table_name}
            WHERE business_id = ?
            AND id = ?
            AND active = 1
            """,
            (
                business_id,
                record_id
            )
        )

        return cursor.fetchone() is not None