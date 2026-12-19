import os
import sqlite3
import tempfile
import unittest
from datetime import date, datetime

from freight.adapters import sqlite_store
from freight.adapters.snapshot import (
    booking_from_dict,
    booking_to_dict,
    event_from_dict,
    event_to_dict,
    quote_from_dict,
    quote_to_dict,
)
from freight.application.ports import NotFound
from freight.domain.addresses import Address
from freight.domain.bookings import COLLECTED, open_booking
from freight.domain.quotes import build_quote
from freight.domain.tracking import TrackingEvent
from tests.support import CONTRACT, EINDHOVEN, make_pricing, make_request


def a_quote():
    request = make_request(customer=CONTRACT, destination=Address(EINDHOVEN, residential=True))
    return build_quote(request, make_pricing(), date(2026, 3, 9))


class SnapshotTest(unittest.TestCase):
    def test_a_quote_survives_storage_with_its_lines(self):
        quote = a_quote()
        self.assertEqual(quote_from_dict(quote_to_dict(quote)), quote)

    def test_a_booking_survives_storage(self):
        booking = open_booking("FQ-2026-000001", a_quote(), date(2026, 3, 2)).moved_to(COLLECTED)
        self.assertEqual(booking_from_dict(booking_to_dict(booking)), booking)

    def test_a_scan_survives_storage(self):
        event = TrackingEvent("FQ-2026-000001", "collected", datetime(2026, 3, 2, 9, 30), "AMS-1")
        self.assertEqual(event_from_dict(event_to_dict(event)), event)


class SqliteStoreTest(unittest.TestCase):
    def setUp(self):
        self.connection = sqlite_store.connect(":memory:")
        self.addCleanup(self.connection.close)
        self.quotes = sqlite_store.SqliteQuotes(self.connection)
        self.bookings = sqlite_store.SqliteBookings(self.connection)

    def test_migrations_run_once(self):
        self.assertEqual(sqlite_store.migrate(self.connection), 0)
        version = self.connection.execute("SELECT MAX(version) FROM schema_version").fetchone()[0]
        self.assertEqual(version, len(sqlite_store.MIGRATIONS))

    def test_quotes_are_numbered_and_returned_as_stored(self):
        quote = a_quote()
        self.assertEqual(self.quotes.add(quote), "Q000001")
        self.assertEqual(self.quotes.add(quote), "Q000002")
        self.assertEqual(self.quotes.get("Q000002"), quote)
        with self.assertRaises(NotFound):
            self.quotes.get("Q000003")

    def test_a_booking_is_saved_and_updated_in_place(self):
        booking = open_booking("FQ-2026-000001", a_quote(), date(2026, 3, 2))
        self.bookings.save(booking)
        self.bookings.save(booking.moved_to(COLLECTED))
        self.assertEqual(self.bookings.get("FQ-2026-000001").status, COLLECTED)
        count = self.connection.execute("SELECT COUNT(*) FROM bookings").fetchone()[0]
        self.assertEqual(count, 1)
        with self.assertRaises(NotFound):
            self.bookings.get("FQ-2026-000002")

    def test_the_sequence_never_repeats(self):
        self.assertEqual([self.bookings.next_sequence() for _ in range(3)], [1, 2, 3])

    def test_scans_come_back_oldest_first(self):
        self.bookings.save(open_booking("FQ-2026-000001", a_quote(), date(2026, 3, 2)))
        for code, hour in (("collected", 9), ("in_transit", 12)):
            self.bookings.add_event(
                TrackingEvent("FQ-2026-000001", code, datetime(2026, 3, 2, hour, 0), "AMS-1")
            )
        self.assertEqual([event.code for event in self.bookings.events("FQ-2026-000001")], ["collected", "in_transit"])
        self.assertEqual(list(self.bookings.events("FQ-2026-000002")), [])

    def test_a_scan_needs_its_booking(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.bookings.add_event(
                TrackingEvent("FQ-2026-000009", "collected", datetime(2026, 3, 2, 9, 0), "AMS-1")
            )


class ReopenTest(unittest.TestCase):
    def test_data_is_still_there_after_reopening_the_file(self):
        handle, path = tempfile.mkstemp(suffix=".db")
        os.close(handle)
        self.addCleanup(os.remove, path)

        first = sqlite_store.connect(path)
        quote_id = sqlite_store.SqliteQuotes(first).add(a_quote())
        first.close()

        second = sqlite_store.connect(path)
        self.addCleanup(second.close)
        self.assertEqual(sqlite_store.SqliteQuotes(second).get(quote_id), a_quote())
        self.assertEqual(sqlite_store.SqliteQuotes(second).add(a_quote()), "Q000002")
