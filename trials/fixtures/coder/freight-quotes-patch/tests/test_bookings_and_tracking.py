import unittest
from datetime import date, datetime

from freight.domain.bookings import (
    BOOKED,
    CANCELLED,
    COLLECTED,
    DELIVERED,
    IN_TRANSIT,
    booking_number,
    open_booking,
)
from freight.domain.errors import InvalidTrackingEvent, InvalidTransition, QuoteExpired
from freight.domain.quotes import build_quote
from freight.domain.tracking import TrackingEvent, apply_event, latest
from tests.support import make_pricing, make_request

NUMBER = "FQ-2026-000001"


def a_quote(valid_until=date(2026, 3, 9)):
    return build_quote(make_request(), make_pricing(), valid_until)


def scan(code, hour, number=NUMBER):
    return TrackingEvent(number, code, datetime(2026, 3, 9, hour, 0), "AMS-1")


class BookingNumberTest(unittest.TestCase):
    def test_carries_the_year_and_a_six_digit_sequence(self):
        self.assertEqual(booking_number(42, date(2026, 3, 2)), "FQ-2026-000042")

    def test_sequence_starts_at_one(self):
        with self.assertRaises(ValueError):
            booking_number(0, date(2026, 3, 2))


class OpenBookingTest(unittest.TestCase):
    def test_a_quote_can_be_accepted_on_its_last_valid_day(self):
        booking = open_booking(NUMBER, a_quote(), date(2026, 3, 9))
        self.assertEqual(booking.status, BOOKED)
        self.assertEqual(booking.booked_on, date(2026, 3, 9))

    def test_a_quote_cannot_be_accepted_the_day_after(self):
        with self.assertRaises(QuoteExpired):
            open_booking(NUMBER, a_quote(), date(2026, 3, 10))


class TransitionTest(unittest.TestCase):
    def setUp(self):
        self.booking = open_booking(NUMBER, a_quote(), date(2026, 3, 2))

    def test_a_booking_moves_forward(self):
        delivered = self.booking.moved_to(COLLECTED).moved_to(IN_TRANSIT).moved_to(DELIVERED)
        self.assertEqual(delivered.status, DELIVERED)
        self.assertFalse(delivered.is_open)

    def test_a_collected_parcel_cannot_be_cancelled(self):
        self.assertEqual(self.booking.moved_to(CANCELLED).status, CANCELLED)
        with self.assertRaises(InvalidTransition):
            self.booking.moved_to(COLLECTED).moved_to(CANCELLED)

    def test_a_booking_cannot_skip_collection(self):
        with self.assertRaises(InvalidTransition):
            self.booking.moved_to(DELIVERED)


class TrackingTest(unittest.TestCase):
    def setUp(self):
        self.booking = open_booking(NUMBER, a_quote(), date(2026, 3, 2))

    def test_scans_move_the_booking(self):
        collected = apply_event(self.booking, scan("collected", 9), [])
        self.assertEqual(collected.status, COLLECTED)
        on_the_van = apply_event(collected, scan("out_for_delivery", 11), [scan("collected", 9)])
        self.assertEqual(on_the_van.status, IN_TRANSIT)

    def test_an_exception_scan_changes_nothing(self):
        collected = self.booking.moved_to(COLLECTED)
        self.assertIs(apply_event(collected, scan("exception", 10), [scan("collected", 9)]), collected)

    def test_refused_scans(self):
        collected = self.booking.moved_to(COLLECTED)
        history = [scan("collected", 9)]
        for event in (
            scan("teleported", 10),
            scan("in_transit", 8),
            scan("in_transit", 10, number="FQ-2026-000002"),
        ):
            with self.subTest(event=event):
                with self.assertRaises(InvalidTrackingEvent):
                    apply_event(collected, event, history)

    def test_nothing_is_scanned_after_delivery(self):
        delivered = self.booking.moved_to(COLLECTED).moved_to(DELIVERED)
        with self.assertRaises(InvalidTrackingEvent):
            apply_event(delivered, scan("in_transit", 12), [])

    def test_latest_scan(self):
        self.assertIsNone(latest([]))
        self.assertEqual(latest([scan("collected", 9), scan("in_transit", 10)]).code, "in_transit")
