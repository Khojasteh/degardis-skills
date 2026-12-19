import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

from freight.adapters import csv_data
from freight.adapters.csv_data import DataFileError
from freight.domain.addresses import Address
from freight.domain.money import Money
from freight.domain.rates import EXPRESS, STANDARD
from freight.wiring import DEFAULT_DATA_DIR


class ShippedDataTest(unittest.TestCase):
    """The files in data/ load, and hold what the documentation says."""

    def test_zones(self):
        zones = csv_data.load_zones(DEFAULT_DATA_DIR / csv_data.ZONES_FILE)
        self.assertEqual(zones.zone_for(Address("1012AB"), Address("5611EM")), "C")
        self.assertEqual(zones.zone_for(Address("1012AB"), Address("1077XX")), "A")
        self.assertEqual(zones.zone_for(Address("3011AA"), Address("9711AA")), "D")

    def test_rates(self):
        rates = csv_data.load_rates(DEFAULT_DATA_DIR / csv_data.RATES_FILE)
        self.assertEqual(len(rates), 48)
        self.assertEqual(rates.base_price("C", STANDARD, 4_200), Money(1244))
        self.assertEqual(rates.base_price("B", EXPRESS, 1_500), Money(1095))

    def test_parameters(self):
        parameters = csv_data.load_parameters(DEFAULT_DATA_DIR / csv_data.PARAMETERS_FILE)
        self.assertEqual(len(parameters), 6)
        self.assertEqual(parameters.decimal("fuel", "percent"), Decimal("6.5"))
        self.assertEqual(parameters.money("residential", "amount_cents"), Money(350))
        self.assertEqual(parameters.money("oversize", "amount_cents"), Money(1500))
        self.assertEqual(parameters.integer("oversize", "longest_side_mm"), 1200)
        self.assertEqual(parameters.decimal("vat", "percent"), Decimal(21))
        self.assertEqual(parameters.integer("invoice", "payment_days"), 14)

    def test_holidays(self):
        calendar = csv_data.load_holidays(DEFAULT_DATA_DIR / csv_data.HOLIDAYS_FILE)
        self.assertFalse(calendar.is_business_day(date(2026, 12, 25)))
        self.assertTrue(calendar.is_business_day(date(2026, 12, 24)))

    def test_customers(self):
        customers = csv_data.load_customers(DEFAULT_DATA_DIR / csv_data.CUSTOMERS_FILE)
        self.assertEqual([customer.customer_id for customer in customers], ["C-1001", "C-2001", "C-2002", "C-3001"])
        self.assertEqual(customers[2].discount_percent, Decimal("12.5"))
        self.assertTrue(customers[3].is_flat)


class BrokenFileTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)

    def write(self, name: str, text: str) -> Path:
        path = self.directory / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_a_wrong_header_is_refused(self):
        path = self.write("rates.csv", "zone,service,weight,price\nA,standard,2000,595\n")
        with self.assertRaises(DataFileError) as raised:
            csv_data.load_rates(path)
        self.assertIn("rates.csv", str(raised.exception))

    def test_a_bad_row_is_named_by_file_and_line(self):
        path = self.write("rates.csv", "zone,service,max_weight_g,price_cents\nA,standard,2000,595\nA,overnight,2000,995\n")
        with self.assertRaises(DataFileError) as raised:
            csv_data.load_rates(path)
        self.assertIn("rates.csv, line 3", str(raised.exception))

    def test_a_parameter_defined_twice_is_refused(self):
        path = self.write("parameters.csv", "owner,parameter,value\nfuel,percent,6.5\nfuel,percent,7\n")
        with self.assertRaises(DataFileError):
            csv_data.load_parameters(path)

    def test_blank_lines_are_skipped(self):
        path = self.write("zones.csv", "origin_prefix,destination_prefix,zone\n1,1,A\n\n1,5,C\n")
        self.assertEqual(len(csv_data.load_zones(path)), 2)

    def test_a_date_that_is_not_a_date(self):
        path = self.write("holidays.csv", "date,name\n2026-13-01,Nothing\n")
        with self.assertRaises(DataFileError):
            csv_data.load_holidays(path)

    def test_customer_terms_are_checked(self):
        path = self.write("customers.csv", "customer_id,name,tier,discount_percent\nC-1,Acme,standard,5\n")
        with self.assertRaises(DataFileError) as raised:
            csv_data.load_customers(path)
        self.assertIn("line 2", str(raised.exception))
