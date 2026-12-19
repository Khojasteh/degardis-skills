import unittest
from datetime import date

from freight.application.dto import QuoteInput
from freight.application.quoting import QuoteService
from freight.domain.customers import WALK_IN
from freight.domain.errors import InvalidShipDate, UnknownCustomer
from freight.domain.money import Money
from tests.support import AMSTERDAM, EINDHOVEN, make_pricing, make_services


def parcel_to_eindhoven(**overrides) -> QuoteInput:
    fields = dict(
        origin_postcode=AMSTERDAM,
        destination_postcode=EINDHOVEN,
        weight_g=4_200,
        length_mm=400,
        width_mm=300,
        height_mm=150,
    )
    fields.update(overrides)
    return QuoteInput(**fields)


class QuoteServiceTest(unittest.TestCase):
    def setUp(self):
        self.wired = make_services(today=date(2026, 3, 2))

    def test_a_quote_is_priced_stored_and_audited(self):
        result = self.wired.quotes.quote(parcel_to_eindhoven())
        self.assertEqual(result.quote_id, "Q000001")
        self.assertEqual(result.quote.total, Money(1325))
        self.assertEqual(self.wired.quotes.get("Q000001"), result.quote)
        self.assertEqual(
            self.wired.audit.entries,
            [("quote.created", {"quote_id": "Q000001", "customer": "walk-in", "total": "13.25"})],
        )

    def test_a_customer_is_quoted_on_their_own_terms(self):
        result = self.wired.quotes.quote(parcel_to_eindhoven(customer_id="C-2001", residential=True))
        self.assertEqual(result.quote.request.customer.name, "Noordzee Outdoor")
        self.assertEqual(result.quote.total, Money(1543))

    def test_an_unknown_customer_is_refused(self):
        with self.assertRaises(UnknownCustomer):
            self.wired.quotes.quote(parcel_to_eindhoven(customer_id="C-9999"))

    def test_without_a_ship_date_the_parcel_ships_the_next_working_day(self):
        result = self.wired.quotes.quote(parcel_to_eindhoven())
        self.assertEqual(result.quote.request.ship_date, date(2026, 3, 3))

    def test_a_quote_is_valid_for_five_working_days(self):
        result = self.wired.quotes.quote(parcel_to_eindhoven())
        self.assertEqual(result.quote.valid_until, date(2026, 3, 9))

    def test_a_refused_ship_date_leaves_no_trace(self):
        with self.assertRaises(InvalidShipDate):
            self.wired.quotes.quote(parcel_to_eindhoven(ship_date=date(2026, 3, 7)))
        self.assertEqual(self.wired.audit.entries, [])


class HolidayQuoteTest(unittest.TestCase):
    def test_before_christmas_the_parcel_ships_after_the_holidays(self):
        wired = make_services(today=date(2026, 12, 24))
        result = wired.quotes.quote(parcel_to_eindhoven())
        self.assertEqual(result.quote.request.ship_date, date(2026, 12, 28))
        self.assertEqual(result.quote.valid_until, date(2027, 1, 4))
        self.assertEqual(result.quote.total, Money(1325))


class PortUseTest(unittest.TestCase):
    def test_the_ports_are_used_once_each_in_this_order(self):
        log = []

        class Clock:
            def today(self):
                log.append("clock.today")
                return date(2026, 3, 2)

        class Customers:
            def get(self, customer_id):
                log.append("customers.get")
                return WALK_IN

        class Quotes:
            def add(self, quote):
                log.append("quotes.add")
                return "Q1"

        class Audit:
            def record(self, action, **details):
                log.append("audit.record")

        service = QuoteService(make_pricing(), Customers(), Quotes(), Clock(), Audit())
        service.quote(parcel_to_eindhoven(customer_id="anyone"))
        self.assertEqual(log, ["clock.today", "customers.get", "quotes.add", "audit.record"])
