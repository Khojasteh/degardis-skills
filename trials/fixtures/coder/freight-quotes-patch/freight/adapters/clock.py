"""Clocks: the real one, and one that stands still for tests and replays."""

from __future__ import annotations

from datetime import date, datetime, time, timedelta


class SystemClock:
    def today(self) -> date:
        return date.today()

    def now(self) -> datetime:
        return datetime.now().replace(microsecond=0)


class FixedClock:
    """A clock that shows the moment it was set to until it is moved."""

    def __init__(self, today: date, at: time = time(9, 0)) -> None:
        self._moment = datetime.combine(today, at)

    def today(self) -> date:
        return self._moment.date()

    def now(self) -> datetime:
        return self._moment

    def advance(self, days: int = 0, hours: int = 0) -> None:
        self._moment += timedelta(days=days, hours=hours)
