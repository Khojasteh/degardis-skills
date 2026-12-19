"""Stores that live in memory: for tests, demos, and the command line's dry runs."""

from __future__ import annotations

from typing import Iterable, Sequence

from freight.application.ports import NotFound
from freight.domain.bookings import Booking
from freight.domain.customers import Customer
from freight.domain.errors import UnknownCustomer
from freight.domain.quotes import Quote
from freight.domain.tracking import TrackingEvent


class InMemoryCustomers:
    def __init__(self, customers: Iterable[Customer] = ()) -> None:
        self._customers = {customer.customer_id: customer for customer in customers}

    def get(self, customer_id: str) -> Customer:
        try:
            return self._customers[customer_id]
        except KeyError:
            raise UnknownCustomer(customer_id) from None


class InMemoryQuotes:
    def __init__(self) -> None:
        self._quotes: dict[str, Quote] = {}

    def add(self, quote: Quote) -> str:
        quote_id = f"Q{len(self._quotes) + 1:06d}"
        self._quotes[quote_id] = quote
        return quote_id

    def get(self, quote_id: str) -> Quote:
        try:
            return self._quotes[quote_id]
        except KeyError:
            raise NotFound(f"quote {quote_id}") from None


class InMemoryBookings:
    def __init__(self) -> None:
        self._bookings: dict[str, Booking] = {}
        self._events: dict[str, list[TrackingEvent]] = {}
        self._sequence = 0

    def next_sequence(self) -> int:
        self._sequence += 1
        return self._sequence

    def save(self, booking: Booking) -> None:
        self._bookings[booking.number] = booking

    def get(self, number: str) -> Booking:
        try:
            return self._bookings[number]
        except KeyError:
            raise NotFound(f"booking {number}") from None

    def add_event(self, event: TrackingEvent) -> None:
        self._events.setdefault(event.booking_number, []).append(event)

    def events(self, number: str) -> Sequence[TrackingEvent]:
        return tuple(self._events.get(number, ()))


class MemoryAudit:
    """An audit log that keeps its entries where a test can read them."""

    def __init__(self) -> None:
        self.entries: list[tuple[str, dict[str, str]]] = []

    def record(self, action: str, **details: str) -> None:
        self.entries.append((action, dict(details)))

    def actions(self) -> list[str]:
        return [action for action, _ in self.entries]
