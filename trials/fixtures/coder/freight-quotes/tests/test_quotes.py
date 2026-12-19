import unittest
from datetime import date
from unittest import mock

from freight.domain import surcharges
from freight.domain.addresses import Address
from freight.domain.calendar import BusinessCalendar
from freight.domain.errors import InvalidShipDate, NoRate, UnknownZone
from freight.domain.money import Money
from freight.domain.parcels import Parcel
from freight.domain.quotes import build_quote, check_ship_date
from freight.domain.rates import EXPRESS, STANDARD
from freight.domain.surcharges import SurchargeContext
from tests.support import CONTRACT, EINDHOVEN, FLAT, make_pricing, make_request, small_parcel

VALID_UNTIL = date(2026, 3, 9)


def amounts(quote):
    return [(line.kind, line.amount.cents) for line in quote.lines]


class BuildQuoteTest(unittest.TestCase):
    def setUp(self):
        self.pricing = make_pricing()

    def test_walk_in_customer_pays_list_price_and_fuel(self):
        quote = build_quote(make_request(), self.pricing, VALID_UNTIL)
        self.assertEqual(quote.zone, "C")
        self.assertEqual(amounts(quote), [("base", 1244), ("fuel", 81)])
        self.assertEqual(quote.total, Money(1325))

    def test_contract_customer_home_delivery(self):
        request = make_request(customer=CONTRACT, destination=Address(EINDHOVEN, residential=True))
        quote = build_quote(request, self.pricing, VALID_UNTIL)
        self.assertEqual(
            amounts(quote),
            [("base", 1244), ("discount", -124), ("fuel", 73), ("residential", 350)],
        )
        self.assertEqual(quote.total, Money(1543))

    def test_flat_customer_home_delivery(self):
        request = make_request(customer=FLAT, destination=Address(EINDHOVEN, residential=True))
        quote = build_quote(request, self.pricing, VALID_UNTIL)
        self.assertEqual(amounts(quote), [("base", 1244), ("discount", -187), ("residential", 350)])
        self.assertEqual(quote.total, Money(1407))

    def test_express_and_oversize(self):
        request = make_request(service=EXPRESS, parcel=Parcel(3_000, 1_300, 150, 100))
        quote = build_quote(request, self.pricing, VALID_UNTIL)
        self.assertEqual(amounts(quote), [("base", 1745), ("fuel", 113), ("oversize", 1500)])

    def test_the_total_is_the_sum_of_the_lines(self):
        request = make_request(customer=CONTRACT, destination=Address(EINDHOVEN, residential=True))
        quote = build_quote(request, self.pricing, VALID_UNTIL)
        self.assertEqual(quote.total.cents, sum(line.amount.cents for line in quote.lines))

    def test_a_line_can_be_found_by_kind(self):
        quote = build_quote(make_request(), self.pricing, VALID_UNTIL)
        self.assertEqual(quote.line("fuel").label, "Fuel surcharge")
        self.assertIsNone(quote.line("residential"))

    def test_a_shipment_the_network_does_not_price(self):
        with self.assertRaises(UnknownZone):
            build_quote(make_request(destination=Address("9711AA")), self.pricing, VALID_UNTIL)
        with self.assertRaises(NoRate):
            build_quote(make_request(parcel=Parcel(25_000, 400, 300, 150)), self.pricing, VALID_UNTIL)

    def test_rules_are_given_the_shipment_as_a_context(self):
        seen = []

        class Recorder:
            kind = "recorder"
            label = "Recorder"

            def amount(self, context):
                seen.append(context)
                return None

        request = make_request(customer=CONTRACT)
        with mock.patch.object(surcharges, "RULES", (Recorder(),)):
            build_quote(request, self.pricing, VALID_UNTIL)
        self.assertEqual(
            seen,
            [
                SurchargeContext(
                    small_parcel(),
                    Address(EINDHOVEN),
                    STANDARD,
                    CONTRACT,
                    Money(1244),
                    Money(1120),
                    self.pricing.parameters,
                )
            ],
        )


class ShipDateTest(unittest.TestCase):
    def setUp(self):
        self.calendar = BusinessCalendar([date(2026, 4, 27)])
        self.today = date(2026, 4, 20)

    def test_today_and_the_horizon_are_both_allowed(self):
        check_ship_date(self.today, self.today, self.calendar)
        check_ship_date(date(2026, 5, 20), self.today, self.calendar)

    def test_refused_dates(self):
        for ship_date in (
            date(2026, 4, 17),  # in the past
            date(2026, 5, 21),  # beyond the horizon
            date(2026, 4, 25),  # a Saturday
            date(2026, 4, 27),  # a holiday
        ):
            with self.subTest(ship_date=ship_date):
                with self.assertRaises(InvalidShipDate):
                    check_ship_date(ship_date, self.today, self.calendar)
