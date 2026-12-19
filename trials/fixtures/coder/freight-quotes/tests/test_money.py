import unittest
from decimal import Decimal

from freight.domain.money import Money, parse_amount, percent_of, total


class MoneyTest(unittest.TestCase):
    def test_amounts_add_and_subtract(self):
        self.assertEqual(Money(1244) + Money(350), Money(1594))
        self.assertEqual(Money(1244) - Money(124), Money(1120))
        self.assertEqual(-Money(124), Money(-124))

    def test_only_whole_cents(self):
        with self.assertRaises(TypeError):
            Money(12.5)
        with self.assertRaises(TypeError):
            Money(True)

    def test_format_shows_two_decimals_and_the_sign(self):
        self.assertEqual(Money(1244).format(), "12.44")
        self.assertEqual(Money(5).format(), "0.05")
        self.assertEqual(Money(-124).format(), "-1.24")

    def test_total_of_nothing_is_zero(self):
        self.assertEqual(total([]), Money(0))
        self.assertEqual(total([Money(100), Money(-30)]), Money(70))


class PercentTest(unittest.TestCase):
    def test_rounds_half_up(self):
        self.assertEqual(percent_of(Money(50), Decimal(1)), Money(1))
        self.assertEqual(percent_of(Money(49), Decimal(1)), Money(0))

    def test_fraction_of_a_percent(self):
        self.assertEqual(percent_of(Money(1120), Decimal("6.5")), Money(73))

    def test_zero_percent_is_zero(self):
        self.assertTrue(percent_of(Money(1244), Decimal(0)).is_zero)


class ParseAmountTest(unittest.TestCase):
    def test_reads_whole_and_decimal_amounts(self):
        self.assertEqual(parse_amount("12.40"), Money(1240))
        self.assertEqual(parse_amount(" 12 "), Money(1200))

    def test_refuses_a_third_decimal(self):
        with self.assertRaises(ValueError):
            parse_amount("12.405")
