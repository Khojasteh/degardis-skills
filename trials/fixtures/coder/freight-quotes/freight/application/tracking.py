"""Tracking: record a scan and keep the booking's status in step with it."""

from __future__ import annotations

from typing import Sequence

from freight.application.ports import AuditLog, BookingStore, Clock
from freight.domain.bookings import Booking
from freight.domain.tracking import TrackingEvent, apply_event


class TrackingService:
    def __init__(self, bookings: BookingStore, clock: Clock, audit: AuditLog) -> None:
        self._bookings = bookings
        self._clock = clock
        self._audit = audit

    def record(self, booking_number: str, code: str, location: str) -> Booking:
        booking = self._bookings.get(booking_number)
        event = TrackingEvent(
            booking_number=booking_number,
            code=code,
            at=self._clock.now(),
            location=location,
        )
        updated = apply_event(booking, event, self._bookings.events(booking_number))
        self._bookings.add_event(event)
        if updated is not booking:
            self._bookings.save(updated)
        self._audit.record("tracking.scan", booking=booking_number, code=code, location=location)
        return updated

    def history(self, booking_number: str) -> Sequence[TrackingEvent]:
        self._bookings.get(booking_number)
        return self._bookings.events(booking_number)
