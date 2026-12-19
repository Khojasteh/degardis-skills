"""Bookings: a quote the customer accepted, and where its parcel has got to."""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date

from freight.domain.errors import InvalidTransition, QuoteExpired
from freight.domain.quotes import Quote

BOOKED = "booked"
COLLECTED = "collected"
IN_TRANSIT = "in_transit"
DELIVERED = "delivered"
CANCELLED = "cancelled"

TRANSITIONS: dict[str, tuple[str, ...]] = {
    BOOKED: (COLLECTED, CANCELLED),
    COLLECTED: (IN_TRANSIT, DELIVERED),
    IN_TRANSIT: (DELIVERED,),
    DELIVERED: (),
    CANCELLED: (),
}


@dataclass(frozen=True)
class Booking:
    number: str
    quote: Quote
    status: str
    booked_on: date

    def moved_to(self, status: str) -> "Booking":
        """The booking in its next status, if the move is allowed."""
        if status not in TRANSITIONS[self.status]:
            raise InvalidTransition(f"{self.number}: {self.status} -> {status}")
        return replace(self, status=status)

    @property
    def is_open(self) -> bool:
        return self.status not in (DELIVERED, CANCELLED)


def booking_number(sequence: int, booked_on: date) -> str:
    """``FQ-2026-000042``: the year of booking and a running number."""
    if sequence <= 0:
        raise ValueError("sequence starts at 1")
    return f"FQ-{booked_on.year}-{sequence:06d}"


def open_booking(number: str, quote: Quote, today: date) -> Booking:
    """Accept a quote. A quote can be accepted through its last valid day."""
    if today > quote.valid_until:
        raise QuoteExpired(f"quote was valid until {quote.valid_until}")
    return Booking(number=number, quote=quote, status=BOOKED, booked_on=today)
