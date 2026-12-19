import os
import tempfile
import unittest
from datetime import date

from freight.adapters.clock import FixedClock
from freight.adapters.memory import MemoryAudit
from freight.application.dto import QuoteInput
from freight.domain.bookings import COLLECTED
from freight.domain.money import Money
from freight.domain.rates import EXPRESS
from freight.wiring import build_services


def express_to_rotterdam() -> QuoteInput:
    return QuoteInput("1012AB", "3011AA", 1_500, 300, 200, 100, service=EXPRESS)


class EndToEndTest(unittest.TestCase):
    """The shipped data and the real wiring, from quote to invoice."""

    def test_quote_book_collect_invoice(self):
        audit = MemoryAudit()
        services = build_services(clock=FixedClock(date(2026, 3, 2)), audit=audit)

        result = services.quotes.quote(express_to_rotterdam())
        self.assertEqual(result.quote.zone, "B")
        self.assertEqual(result.quote.total, Money(1166))

        booking = services.bookings.book(result.quote_id)
        services.tracking.record(booking.number, "collected", "AMS-1")
        invoice = services.invoices.invoice(booking.number)
        self.assertEqual((invoice.net, invoice.vat, invoice.gross), (Money(1166), Money(245), Money(1411)))
        self.assertEqual(invoice.due_on, date(2026, 3, 16))
        self.assertEqual(
            audit.actions(),
            ["quote.created", "booking.opened", "tracking.scan", "invoice.issued"],
        )

    def test_customers_come_from_the_data_directory(self):
        services = build_services(clock=FixedClock(date(2026, 3, 2)))
        quote = services.quotes.quote(
            QuoteInput("1012AB", "5611EM", 4_200, 400, 300, 150, customer_id="C-3001", residential=True)
        ).quote
        self.assertEqual(quote.total, Money(1407))


class DatabaseWiringTest(unittest.TestCase):
    def test_a_booking_made_in_one_process_is_found_by_the_next(self):
        handle, path = tempfile.mkstemp(suffix=".db")
        os.close(handle)
        self.addCleanup(os.remove, path)

        first = build_services(database=path, clock=FixedClock(date(2026, 3, 2)))
        number = first.bookings.book(first.quotes.quote(express_to_rotterdam()).quote_id).number
        first.close()

        second = build_services(database=path, clock=FixedClock(date(2026, 3, 3)))
        self.addCleanup(second.close)
        self.assertEqual(second.tracking.record(number, "collected", "AMS-1").status, COLLECTED)
        self.assertEqual(second.invoices.invoice(number).gross, Money(1411))
