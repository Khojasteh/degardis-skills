"""Working days. Depots collect Monday to Friday, except on holidays."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Iterable

SATURDAY = 5


class BusinessCalendar:
    def __init__(self, holidays: Iterable[date] = ()) -> None:
        self._holidays = frozenset(holidays)

    def __len__(self) -> int:
        return len(self._holidays)

    def is_business_day(self, day: date) -> bool:
        return day.weekday() < SATURDAY and day not in self._holidays

    def next_business_day(self, after: date) -> date:
        """The first working day strictly after ``after``."""
        day = after + timedelta(days=1)
        while not self.is_business_day(day):
            day += timedelta(days=1)
        return day

    def add_business_days(self, start: date, count: int) -> date:
        """The day ``count`` working days after ``start``."""
        if count < 0:
            raise ValueError("count must not be negative")
        day = start
        for _ in range(count):
            day = self.next_business_day(day)
        return day
