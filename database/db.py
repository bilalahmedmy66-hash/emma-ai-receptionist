import os
import sqlite3
from threading import local

DB_PATH = os.path.abspath("emma_v2.db")

print("=" * 60)
print("EMMA V2 DATABASE")
print("DATABASE PATH:", DB_PATH)
print("=" * 60)

_state = local()


def _create_connection():
    connection = sqlite3.connect(
        DB_PATH,
        check_same_thread=False,
        timeout=30,
    )
    connection.row_factory = sqlite3.Row
    return connection


def get_connection():
    """Return a live connection for the current execution context."""
    conn = getattr(_state, "conn", None)

    if conn is None:
        conn = _create_connection()
        _state.conn = conn
        return conn

    try:
        conn.execute("SELECT 1")
        return conn
    except sqlite3.Error:
        try:
            conn.close()
        except Exception:
            pass
        conn = _create_connection()
        _state.conn = conn
        return conn


def get_cursor():
    return get_connection().cursor()


class _ConnectionProxy:
    """Backward-compatible proxy for legacy modules importing `conn`.

    It never holds a permanently stale sqlite connection. Every operation
    resolves the current live connection through get_connection().
    """

    def __getattr__(self, name):
        return getattr(get_connection(), name)

    def cursor(self, *args, **kwargs):
        return get_connection().cursor(*args, **kwargs)

    def commit(self):
        return get_connection().commit()

    def rollback(self):
        return get_connection().rollback()

    def close(self):
        # Close only the current context connection. A later get_connection()
        # automatically opens a fresh one.
        conn = getattr(_state, "conn", None)
        if conn is not None:
            try:
                conn.close()
            finally:
                _state.conn = None


class _CursorProxy:
    """Backward-compatible cursor used by older modules.

    A real cursor is kept only for the current operation so execute/fetch
    sequences continue to work, while closed connections are recovered.
    """

    def __init__(self):
        self._local = local()

    def _cursor(self):
        cur = getattr(self._local, "cursor", None)
        conn = get_connection()

        # A cursor from a closed/replaced connection is discarded.
        if cur is None:
            cur = conn.cursor()
            self._local.cursor = cur
        return cur

    def execute(self, *args, **kwargs):
        try:
            return self._cursor().execute(*args, **kwargs)
        except sqlite3.Error:
            self._local.cursor = get_connection().cursor()
            return self._local.cursor.execute(*args, **kwargs)

    def executemany(self, *args, **kwargs):
        try:
            return self._cursor().executemany(*args, **kwargs)
        except sqlite3.Error:
            self._local.cursor = get_connection().cursor()
            return self._local.cursor.executemany(*args, **kwargs)

    def executescript(self, *args, **kwargs):
        try:
            return self._cursor().executescript(*args, **kwargs)
        except sqlite3.Error:
            self._local.cursor = get_connection().cursor()
            return self._local.cursor.executescript(*args, **kwargs)

    def __getattr__(self, name):
        return getattr(self._cursor(), name)


# Legacy compatibility: existing modules can still do
# `from database.db import conn, cursor` without importing stale objects.
conn = _ConnectionProxy()
cursor = _CursorProxy()

# Initialize once so startup verifies that the database is reachable.
get_connection()

print("Emma V2 database initialized successfully.")
print("Database:", DB_PATH)
