import unittest
from dataclasses import replace
from datetime import date

from freight.domain.addresses import Address
from freight.domain.bookings import CANCELLED, COLLECTED, open_booking
from freight.domain.errors import InvalidTransition, UnmappedLine
from freight.domain.invoices import LINE_ACCOUNTS, invoice_for, invoice_number
from freight.domain.lines import PriceLine
from freight.domain.money import Money
from freight.domain.quotes import build_quote
from tests.support import CONTRACT, EINDHOVEN, make_pricing, make_request

ISSUED = date(2026, 3, 10)


class InvoiceTest(unittest.TestCase):
    def setUp(self):
        self.pricing = make_pricing()
        request = make_request(customer=CONTRACT, destination=Address(EINDHOVEN, residential=True))
        quote = build_quote(request, self.pricing, date(2026, 3, 9))
        self.booked = open_booking("FQ-2026-000042", quote, date(2026, 3, 2))
        self.collected = self.booked.moved_to(COLLECTED)

    def test_one_invoice_line_per_price_line_on_its_ledger_account(self):
        invoice = invoice_for(self.collected, ISSUED, self.pricing.parameters)
        self.assertEqual(
            [(line.account, line.description, line.net.cents) for line in invoice.lines],
            [
                ("4000", "Base freight", 1244),
                ("4010", "Contract discount", -124),
                ("4100", "Fuel surcharge", 73),
                ("4110", "Residential delivery", 350),
            ],
        )

    def test_vat_is_charged_on_the_net_total(self):
        invoice = invoice_for(self.collected, ISSUED, self.pricing.parameters)
        self.assertEqual(invoice.net, Money(1543))
        self.assertEqual(invoice.vat, Money(324))
        self.assertEqual(invoice.gross, Money(1867))

    def test_numbered_after_the_booking_and_due_after_the_payment_term(self):
        invoice = invoice_for(self.collected, ISSUED, self.pricing.parameters)
        self.assertEqual(invoice.number, "INV-2026-000042")
        self.assertEqual(invoice.booking_number, "FQ-2026-000042")
        self.assertEqual(invoice.due_on, date(2026, 3, 24))

    def test_nothing_is_invoiced_before_collection_or_after_cancellation(self):
        for booking in (self.booked, self.booked.moved_to(CANCELLED)):
            with self.subTest(status=booking.status):
                with self.assertRaises(InvalidTransition):
                    invoice_for(booking, ISSUED, self.pricing.parameters)

    def test_a_line_without_a_ledger_account_stops_the_invoice(self):
        quote = self.collected.quote
        odd = replace(quote, lines=quote.lines + (PriceLine("customs", "Customs handling", Money(900)),))
        with self.assertRaises(UnmappedLine):
            invoice_for(replace(self.collected, quote=odd), ISSUED, self.pricing.parameters)

    def test_five_kinds_of_line_have_an_account(self):
        self.assertEqual(len(LINE_ACCOUNTS), 5)
        self.assertEqual(sorted(LINE_ACCOUNTS.values()), ["4000", "4010", "4100", "4110", "4120"])


class InvoiceNumberTest(unittest.TestCase):
    def test_only_booking_numbers_are_accepted(self):
        self.assertEqual(invoice_number("FQ-2026-000042"), "INV-2026-000042")
        with self.assertRaises(ValueError):
            invoice_number("Q000001")
