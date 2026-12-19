"""Ports: what the use cases need from the outside world.

An adapter implements a port. The use cases depend on these protocols and
never on an adapter, which is what lets them run in tests without files, a
database, or the real clock.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Protocol, Sequence

from freight.domain.bookings import Booking
from freight.domain.customers import Customer
from freight.domain.quotes import Quote
from freight.domain.tracking import TrackingEvent


class NotFound(LookupError):
    """A store was asked for something it does not hold."""


class Clock(Protocol):
    def today(self) -> date: ...

    def now(self) -> datetime: ...


class CustomerDirectory(Protocol):
    def get(self, customer_id: str) -> Customer:
        """The customer, or ``UnknownCustomer``."""


class QuoteStore(Protocol):
    def add(self, quote: Quote) -> str:
        """Keep the quote and return the identifier it can be fetched by."""

    def get(self, quote_id: str) -> Quote:
        """The quote, or ``NotFound``."""


class BookingStore(Protocol):
    def next_sequence(self) -> int:
        """A running number that is never handed out twice."""

    def save(self, booking: Booking) -> None: ...

    def get(self, number: str) -> Booking:
        """The booking, or ``NotFound``."""

    def add_event(self, event: TrackingEvent) -> None: ...

    def events(self, number: str) -> Sequence[TrackingEvent]:
        """The booking's scans, oldest first."""


class AuditLog(Protocol):
    def record(self, action: str, **details: str) -> None: ...
