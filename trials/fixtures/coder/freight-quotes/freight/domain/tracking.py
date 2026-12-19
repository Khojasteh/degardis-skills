"""Tracking: the scans a parcel collects on its way, and what they mean."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Sequence

from freight.domain.bookings import COLLECTED, DELIVERED, IN_TRANSIT, Booking
from freight.domain.errors import InvalidTrackingEvent

SCAN_COLLECTED = "collected"
SCAN_IN_TRANSIT = "in_transit"
SCAN_OUT_FOR_DELIVERY = "out_for_delivery"
SCAN_DELIVERED = "delivered"
SCAN_EXCEPTION = "exception"

# The booking status a scan leads to. An exception scan changes nothing.
STATUS_AFTER: dict[str, str | None] = {
    SCAN_COLLECTED: COLLECTED,
    SCAN_IN_TRANSIT: IN_TRANSIT,
    SCAN_OUT_FOR_DELIVERY: IN_TRANSIT,
    SCAN_DELIVERED: DELIVERED,
    SCAN_EXCEPTION: None,
}


@dataclass(frozen=True)
class TrackingEvent:
    booking_number: str
    code: str
    at: datetime
    location: str


def apply_event(booking: Booking, event: TrackingEvent, history: Sequence[TrackingEvent]) -> Booking:
    """The booking after ``event``, given the events already recorded for it."""
    if event.code not in STATUS_AFTER:
        raise InvalidTrackingEvent(f"unknown scan code {event.code!r}")
    if event.booking_number != booking.number:
        raise InvalidTrackingEvent("event belongs to another booking")
    if not booking.is_open:
        raise InvalidTrackingEvent(f"{booking.number} is {booking.status}")
    if history and event.at < history[-1].at:
        raise InvalidTrackingEvent("event is earlier than the last recorded scan")

    target = STATUS_AFTER[event.code]
    if target is None or target == booking.status:
        return booking
    return booking.moved_to(target)


def latest(history: Sequence[TrackingEvent]) -> TrackingEvent | None:
    return history[-1] if history else None
