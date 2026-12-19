import unittest

from freight.domain.addresses import Address, normalize_postcode
from freight.domain.errors import InvalidAddress, UnknownZone
from freight.domain.zones import ZoneRow, ZoneTable


class PostcodeTest(unittest.TestCase):
    def test_spaces_and_case_do_not_matter(self):
        self.assertEqual(normalize_postcode("1012 ab"), "1012AB")
        self.assertEqual(Address(" 5611em ").postcode, "5611EM")

    def test_refuses_what_is_not_a_postcode(self):
        for text in ("", "1012", "1012A", "ABCD12", "0123AB", "1012ABC"):
            with self.subTest(text=text):
                with self.assertRaises(InvalidAddress):
                    normalize_postcode(text)

    def test_only_served_countries(self):
        with self.assertRaises(InvalidAddress):
            Address("1012AB", country="BE")

    def test_area_is_the_four_digits(self):
        self.assertEqual(Address("5611EM").area, "5611")


class ZoneTableTest(unittest.TestCase):
    def setUp(self):
        self.table = ZoneTable(
            [
                ZoneRow("1", "1", "B"),
                ZoneRow("10", "10", "A"),
                ZoneRow("1", "5", "C"),
            ]
        )

    def test_the_most_specific_row_wins(self):
        self.assertEqual(self.table.zone_for(Address("1012AB"), Address("1077XX")), "A")
        self.assertEqual(self.table.zone_for(Address("1012AB"), Address("1811AA")), "B")

    def test_direction_matters(self):
        self.assertEqual(self.table.zone_for(Address("1012AB"), Address("5611EM")), "C")
        with self.assertRaises(UnknownZone):
            self.table.zone_for(Address("5611EM"), Address("1012AB"))

    def test_uncovered_destination(self):
        with self.assertRaises(UnknownZone):
            self.table.zone_for(Address("1012AB"), Address("9711AA"))
