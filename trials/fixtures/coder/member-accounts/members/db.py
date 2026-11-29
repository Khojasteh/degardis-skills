"""Database connection and schema migrations."""

import os
import sqlite3

DEFAULT_PATH = os.path.join("data", "members.db")

# Applied in order. PRAGMA user_version records how many have run.
MIGRATIONS = [
    """
    CREATE TABLE accounts (
        id INTEGER PRIMARY KEY,
        email TEXT NOT NULL UNIQUE,
        name TEXT NOT NULL,
        created_at TEXT NOT NULL
    )
    """,
    "CREATE INDEX accounts_by_name ON accounts (name)",
]

_shared = None


def connect(path):
    """Open the database at `path` and apply any pending migrations."""
    conn = sqlite3.connect(path)
    migrate(conn)
    return conn


def migrate(conn):
    (applied,) = conn.execute("PRAGMA user_version").fetchone()
    for number, statement in enumerate(MIGRATIONS[applied:], start=applied + 1):
        with conn:
            conn.execute(statement)
            conn.execute(f"PRAGMA user_version = {number}")


def shared_connection():
    """Return the process-wide connection, opening it on first use.

    The database path comes from the MEMBERS_DB environment variable, or
    data/members.db when it is unset.
    """
    global _shared
    if _shared is None:
        _shared = connect(os.environ.get("MEMBERS_DB", DEFAULT_PATH))
    return _shared
