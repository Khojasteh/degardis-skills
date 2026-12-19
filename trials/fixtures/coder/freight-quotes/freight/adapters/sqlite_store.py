"""Quotes and bookings in SQLite.

The schema is built by running ``MIGRATIONS`` in order. Each migration that
has run is recorded, so opening a database only runs what is new to it.
"""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from typing import Sequence

from freight.adapters.snapshot import (
    booking_from_dict,
    booking_to_dict,
    quote_from_dict,
    quote_to_dict,
)
from freight.application.ports import NotFound
from freight.domain.bookings import Booking
from freight.domain.quotes import Quote
from freight.domain.tracking import TrackingEvent

MIGRATIONS: tuple[str, ...] = (
    "CREATE TABLE quotes (quote_id TEXT PRIMARY KEY, body TEXT NOT NULL)",
    "CREATE TABLE bookings (number TEXT PRIMARY KEY, status TEXT NOT NULL, body TEXT NOT NULL)",
    "CREATE TABLE counters (name TEXT PRIMARY KEY, value INTEGER NOT NULL)",
    """CREATE TABLE events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        booking_number TEXT NOT NULL REFERENCES bookings (number),
        code TEXT NOT NULL,
        at TEXT NOT NULL,
        location TEXT NOT NULL
    )""",
    "CREATE INDEX events_by_booking ON events (booking_number, id)",
)


def connect(path: str) -> sqlite3.Connection:
    """Open the database at ``path`` and bring its schema up to date."""
    connection = sqlite3.connect(path)
    connection.execute("PRAGMA foreign_keys = ON")
    migrate(connection)
    return connection


def migrate(connection: sqlite3.Connection) -> int:
    """Run the migrations this database has not seen. Returns how many ran."""
    connection.execute("CREATE TABLE IF NOT EXISTS schema_version (version INTEGER NOT NULL)")
    row = connection.execute("SELECT MAX(version) FROM schema_version").fetchone()
    done = row[0] or 0
    for version, statement in enumerate(MIGRATIONS[done:], start=done + 1):
        with connection:
            connection.execute(statement)
            connection.execute("INSERT INTO schema_version (version) VALUES (?)", (version,))
    return len(MIGRATIONS) - done


def _next(connection: sqlite3.Connection, name: str) -> int:
    with connection:
        connection.execute(
            "INSERT INTO counters (name, value) VALUES (?, 1) "
            "ON CONFLICT (name) DO UPDATE SET value = value + 1",
            (name,),
        )
        return connection.execute("SELECT value FROM counters WHERE name = ?", (name,)).fetchone()[0]


class SqliteQuotes:
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection

    def add(self, quote: Quote) -> str:
        quote_id = f"Q{_next(self._connection, 'quote'):06d}"
        with self._connection:
            self._connection.execute(
                "INSERT INTO quotes (quote_id, body) VALUES (?, ?)",
                (quote_id, json.dumps(quote_to_dict(quote))),
            )
        return quote_id

    def get(self, quote_id: str) -> Quote:
        row = self._connection.execute(
            "SELECT body FROM quotes WHERE quote_id = ?", (quote_id,)
        ).fetchone()
        if row is None:
            raise NotFound(f"quote {quote_id}")
        return quote_from_dict(json.loads(row[0]))


class SqliteBookings:
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection

    def next_sequence(self) -> int:
        return _next(self._connection, "booking")

    def save(self, booking: Booking) -> None:
        with self._connection:
            self._connection.execute(
                "INSERT INTO bookings (number, status, body) VALUES (?, ?, ?) "
                "ON CONFLICT (number) DO UPDATE SET status = excluded.status, body = excluded.body",
                (booking.number, booking.status, json.dumps(booking_to_dict(booking))),
            )

    def get(self, number: str) -> Booking:
        row = self._connection.execute(
            "SELECT body FROM bookings WHERE number = ?", (number,)
        ).fetchone()
        if row is None:
            raise NotFound(f"booking {number}")
        return booking_from_dict(json.loads(row[0]))

    def add_event(self, event: TrackingEvent) -> None:
        with self._connection:
            self._connection.execute(
                "INSERT INTO events (booking_number, code, at, location) VALUES (?, ?, ?, ?)",
                (event.booking_number, event.code, event.at.isoformat(), event.location),
            )

    def events(self, number: str) -> Sequence[TrackingEvent]:
        rows = self._connection.execute(
            "SELECT code, at, location FROM events WHERE booking_number = ? ORDER BY id",
            (number,),
        ).fetchall()
        return tuple(
            TrackingEvent(number, code, datetime.fromisoformat(at), location)
            for code, at, location in rows
        )
