import unittest
from datetime import date

from freight.domain.calendar import BusinessCalendar


class BusinessCalendarTest(unittest.TestCase):
    def setUp(self):
        self.calendar = BusinessCalendar([date(2026, 12, 25), date(2026, 4, 27)])

    def test_weekends_and_holidays_are_not_working_days(self):
        self.assertTrue(self.calendar.is_business_day(date(2026, 12, 24)))
        self.assertFalse(self.calendar.is_business_day(date(2026, 12, 25)))
        self.assertFalse(self.calendar.is_business_day(date(2026, 12, 26)))
        self.assertFalse(self.calendar.is_business_day(date(2026, 12, 27)))

    def test_next_working_day_is_strictly_later(self):
        self.assertEqual(self.calendar.next_business_day(date(2026, 3, 2)), date(2026, 3, 3))
        self.assertEqual(self.calendar.next_business_day(date(2026, 3, 6)), date(2026, 3, 9))

    def test_next_working_day_skips_a_holiday_before_a_weekend(self):
        self.assertEqual(self.calendar.next_business_day(date(2026, 12, 24)), date(2026, 12, 28))

    def test_adding_working_days(self):
        self.assertEqual(self.calendar.add_business_days(date(2026, 3, 2), 5), date(2026, 3, 9))
        self.assertEqual(self.calendar.add_business_days(date(2026, 4, 24), 1), date(2026, 4, 28))
        self.assertEqual(self.calendar.add_business_days(date(2026, 3, 2), 0), date(2026, 3, 2))

    def test_cannot_count_backwards(self):
        with self.assertRaises(ValueError):
            self.calendar.add_business_days(date(2026, 3, 2), -1)
