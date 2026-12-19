import unittest

from freight.domain.errors import InvalidParcel
from freight.domain.parcels import Parcel


class BillableWeightTest(unittest.TestCase):
    def test_heavy_small_parcel_bills_at_its_weight(self):
        parcel = Parcel(weight_g=4_200, length_mm=400, width_mm=300, height_mm=150)
        self.assertEqual(parcel.volumetric_weight_g, 3_600)
        self.assertEqual(parcel.billable_weight_g, 4_200)

    def test_light_bulky_parcel_bills_at_its_volume(self):
        parcel = Parcel(weight_g=1_000, length_mm=600, width_mm=400, height_mm=400)
        self.assertEqual(parcel.billable_weight_g, 19_200)

    def test_volumetric_weight_rounds_up(self):
        parcel = Parcel(weight_g=1, length_mm=101, width_mm=100, height_mm=100)
        self.assertEqual(parcel.volumetric_weight_g, 202)


class SizeTest(unittest.TestCase):
    def test_longest_side_does_not_depend_on_how_the_parcel_is_measured(self):
        self.assertEqual(Parcel(500, 100, 900, 200).longest_side_mm, 900)
        self.assertEqual(Parcel(500, 900, 200, 100).longest_side_mm, 900)

    def test_girth_is_longest_side_plus_twice_the_others(self):
        self.assertEqual(Parcel(500, 1000, 300, 200).girth_mm, 2_000)


class LimitsTest(unittest.TestCase):
    def test_refuses_what_the_network_cannot_carry(self):
        for fields in (
            dict(weight_g=0, length_mm=100, width_mm=100, height_mm=100),
            dict(weight_g=70_001, length_mm=100, width_mm=100, height_mm=100),
            dict(weight_g=500, length_mm=2_701, width_mm=100, height_mm=100),
            dict(weight_g=500, length_mm=2_000, width_mm=600, height_mm=500),
            dict(weight_g=500, length_mm=100, width_mm=-1, height_mm=100),
        ):
            with self.subTest(fields=fields):
                with self.assertRaises(InvalidParcel):
                    Parcel(**fields)

    def test_accepts_a_parcel_exactly_at_the_limits(self):
        Parcel(weight_g=70_000, length_mm=2_700, width_mm=400, height_mm=250)
