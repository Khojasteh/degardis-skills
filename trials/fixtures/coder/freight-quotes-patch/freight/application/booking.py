"""Booking: accept a quote, or cancel a booking that has not been collected."""

from __future__ import annotations

from freight.application.ports import AuditLog, BookingStore, Clock, QuoteStore
from freight.domain.bookings import CANCELLED, Booking, booking_number, open_booking


class BookingService:
    def __init__(
        self,
        quotes: QuoteStore,
        bookings: BookingStore,
        clock: Clock,
        audit: AuditLog,
    ) -> None:
        self._quotes = quotes
        self._bookings = bookings
        self._clock = clock
        self._audit = audit

    def book(self, quote_id: str) -> Booking:
        quote = self._quotes.get(quote_id)
        today = self._clock.today()
        number = booking_number(self._bookings.next_sequence(), today)
        booking = open_booking(number, quote, today)
        self._bookings.save(booking)
        self._audit.record("booking.opened", booking=number, quote_id=quote_id)
        return booking

    def cancel(self, number: str) -> Booking:
        cancelled = self._bookings.get(number).moved_to(CANCELLED)
        self._bookings.save(cancelled)
        self._audit.record("booking.cancelled", booking=number)
        return cancelled

    def get(self, number: str) -> Booking:
        return self._bookings.get(number)
