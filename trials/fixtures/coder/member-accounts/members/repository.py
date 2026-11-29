"""Account persistence."""

import sqlite3

from .models import Account

_COLUMNS = "id, email, name, created_at"


class DuplicateEmail(Exception):
    """Raised when an account already uses the email address."""


class AccountRepository:
    def __init__(self, conn):
        self._conn = conn

    def add(self, email, name, created_at):
        """Insert an account and return it; raise DuplicateEmail if the address is taken."""
        try:
            with self._conn:
                cursor = self._conn.execute(
                    "INSERT INTO accounts (email, name, created_at) VALUES (?, ?, ?)",
                    (email, name, created_at),
                )
        except sqlite3.IntegrityError:
            raise DuplicateEmail(email) from None
        return Account(cursor.lastrowid, email, name, created_at)

    def get_by_email(self, email):
        """Return the account using `email`, or None."""
        row = self._conn.execute(
            f"SELECT {_COLUMNS} FROM accounts WHERE email = ?", (email,)
        ).fetchone()
        return Account(*row) if row else None

    def search_by_name(self, fragment):
        """Return accounts whose name contains `fragment`, for the admin console."""
        rows = self._conn.execute(
            f"SELECT {_COLUMNS} FROM accounts WHERE name LIKE ? ORDER BY name",
            (f"%{fragment}%",),
        ).fetchall()
        return [Account(*row) for row in rows]
