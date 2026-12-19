import unittest
from datetime import date

from freight.application.ports import NotFound
from freight.domain.bookings import BOOKED, CANCELLED, COLLECTED, DELIVERED, IN_TRANSIT
from freight.domain.errors import InvalidTrackingEvent, InvalidTransition, QuoteExpired
from freight.domain.money import Money
from tests.support import make_services
from tests.test_quoting_service import parcel_to_eindhoven


class BookingServiceTest(unittest.TestCase):
    def setUp(self):
        self.wired = make_services(today=date(2026, 3, 2))
        self.quote_id = self.wired.quotes.quote(parcel_to_eindhoven()).quote_id

    def test_accepting_a_quote_opens_a_numbered_booking(self):
        booking = self.wired.bookings.book(self.quote_id)
        self.assertEqual(booking.number, "FQ-2026-000001")
        self.assertEqual(booking.status, BOOKED)
        self.assertEqual(self.wired.bookings.get("FQ-2026-000001"), booking)
        self.assertEqual(self.wired.audit.actions(), ["quote.created", "booking.opened"])

    def test_bookings_are_numbered_in_sequence(self):
        self.wired.bookings.book(self.quote_id)
        second = self.wired.bookings.book(self.wired.quotes.quote(parcel_to_eindhoven()).quote_id)
        self.assertEqual(second.number, "FQ-2026-000002")

    def test_an_expired_quote_cannot_be_booked(self):
        self.wired.clock.advance(days=8)
        with self.assertRaises(QuoteExpired):
            self.wired.bookings.book(self.quote_id)
        with self.assertRaises(NotFound):
            self.wired.bookings.get("FQ-2026-000001")

    def test_an_unknown_quote(self):
        with self.assertRaises(NotFound):
            self.wired.bookings.book("Q999999")

    def test_a_booking_can_be_cancelled_until_collection(self):
        number = self.wired.bookings.book(self.quote_id).number
        self.assertEqual(self.wired.bookings.cancel(number).status, CANCELLED)
        self.assertEqual(self.wired.bookings.get(number).status, CANCELLED)

        other = self.wired.bookings.book(self.wired.quotes.quote(parcel_to_eindhoven()).quote_id).number
        self.wired.tracking.record(other, "collected", "AMS-1")
        with self.assertRaises(InvalidTransition):
            self.wired.bookings.cancel(other)


class TrackingServiceTest(unittest.TestCase):
    def setUp(self):
        self.wired = make_services(today=date(2026, 3, 2))
        quote_id = self.wired.quotes.quote(parcel_to_eindhoven()).quote_id
        self.number = self.wired.bookings.book(quote_id).number

    def test_scans_are_kept_in_order_and_move_the_booking(self):
        self.assertEqual(self.wired.tracking.record(self.number, "collected", "AMS-1").status, COLLECTED)
        self.wired.clock.advance(hours=3)
        self.assertEqual(self.wired.tracking.record(self.number, "in_transit", "UTR-2").status, IN_TRANSIT)
        self.wired.clock.advance(days=1)
        self.assertEqual(self.wired.tracking.record(self.number, "delivered", "EIN-4").status, DELIVERED)
        self.assertEqual(
            [(event.code, event.location) for event in self.wired.tracking.history(self.number)],
            [("collected", "AMS-1"), ("in_transit", "UTR-2"), ("delivered", "EIN-4")],
        )
        self.assertEqual(self.wired.bookings.get(self.number).status, DELIVERED)

    def test_a_refused_scan_is_not_recorded(self):
        with self.assertRaises(InvalidTrackingEvent):
            self.wired.tracking.record(self.number, "teleported", "AMS-1")
        self.assertEqual(list(self.wired.tracking.history(self.number)), [])

    def test_history_of_an_unknown_booking(self):
        with self.assertRaises(NotFound):
            self.wired.tracking.history("FQ-2026-000099")


class InvoiceServiceTest(unittest.TestCase):
    def setUp(self):
        self.wired = make_services(today=date(2026, 3, 2))
        quote_id = self.wired.quotes.quote(parcel_to_eindhoven(customer_id="C-2001", residential=True)).quote_id
        self.number = self.wired.bookings.book(quote_id).number

    def test_a_collected_booking_is_invoiced_on_the_day_asked(self):
        self.wired.tracking.record(self.number, "collected", "AMS-1")
        self.wired.clock.advance(days=1)
        invoice = self.wired.invoices.invoice(self.number)
        self.assertEqual(invoice.issued_on, date(2026, 3, 3))
        self.assertEqual(invoice.gross, Money(1867))
        self.assertEqual(
            self.wired.audit.entries[-1],
            ("invoice.issued", {"invoice": "INV-2026-000001", "booking": self.number, "gross": "18.67"}),
        )

    def test_a_booking_that_was_not_collected_is_not_invoiced(self):
        with self.assertRaises(InvalidTransition):
            self.wired.invoices.invoice(self.number)
