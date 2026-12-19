import unittest
from decimal import Decimal

from freight.domain.customers import CONTRACT_TIER, FLAT_TIER, STANDARD_TIER, WALK_IN, Customer
from freight.domain.errors import NoRate
from freight.domain.money import Money
from freight.domain.parameters import MissingParameter, ParameterTable
from freight.domain.rates import EXPRESS, STANDARD, RateBand, RateCard


class RateCardTest(unittest.TestCase):
    def setUp(self):
        self.card = RateCard(
            [
                RateBand("C", STANDARD, 20_000, Money(2095)),
                RateBand("C", STANDARD, 5_000, Money(1244)),
                RateBand("C", EXPRESS, 5_000, Money(1745)),
            ]
        )

    def test_a_parcel_takes_the_lightest_band_that_holds_it(self):
        self.assertEqual(self.card.base_price("C", STANDARD, 4_200), Money(1244))
        self.assertEqual(self.card.base_price("C", STANDARD, 5_000), Money(1244))
        self.assertEqual(self.card.base_price("C", STANDARD, 5_001), Money(2095))

    def test_services_are_priced_separately(self):
        self.assertEqual(self.card.base_price("C", EXPRESS, 4_200), Money(1745))

    def test_no_rate(self):
        for zone, service, weight in (("C", STANDARD, 20_001), ("D", STANDARD, 100), ("C", "overnight", 100)):
            with self.subTest(zone=zone, service=service, weight=weight):
                with self.assertRaises(NoRate):
                    self.card.base_price(zone, service, weight)


class CustomerTest(unittest.TestCase):
    def test_walk_in_pays_list_price(self):
        self.assertEqual(WALK_IN.tier, STANDARD_TIER)
        self.assertEqual(WALK_IN.discount_percent, 0)
        self.assertFalse(WALK_IN.is_flat)

    def test_flat_customers_are_marked(self):
        self.assertTrue(Customer("C-3001", "Maas Meubel", FLAT_TIER, Decimal(15)).is_flat)
        self.assertFalse(Customer("C-2001", "Noordzee Outdoor", CONTRACT_TIER, Decimal(10)).is_flat)

    def test_terms_that_make_no_sense_are_refused(self):
        with self.assertRaises(ValueError):
            Customer("C-1", "A", "gold")
        with self.assertRaises(ValueError):
            Customer("C-1", "A", STANDARD_TIER, Decimal(5))
        with self.assertRaises(ValueError):
            Customer("C-1", "A", CONTRACT_TIER, Decimal(51))


class ParameterTableTest(unittest.TestCase):
    def setUp(self):
        self.table = ParameterTable(
            {("fuel", "percent"): "6.5", ("oversize", "longest_side_mm"): "1200", ("vat", "percent"): "x"}
        )

    def test_reads_numbers_in_the_form_a_rule_needs(self):
        self.assertEqual(self.table.decimal("fuel", "percent"), Decimal("6.5"))
        self.assertEqual(self.table.integer("oversize", "longest_side_mm"), 1200)
        self.assertEqual(self.table.money("oversize", "longest_side_mm"), Money(1200))

    def test_a_missing_parameter_names_itself(self):
        with self.assertRaises(MissingParameter) as raised:
            self.table.decimal("fuel", "cap_cents")
        self.assertIn("fuel.cap_cents", str(raised.exception))
        self.assertFalse(self.table.has("fuel", "cap_cents"))

    def test_a_value_of_the_wrong_form_is_an_error(self):
        with self.assertRaises(ValueError):
            self.table.decimal("vat", "percent")
        with self.assertRaises(ValueError):
            self.table.integer("fuel", "percent")
