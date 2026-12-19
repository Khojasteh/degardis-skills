"""Invoicing: produce the invoice for a shipment that has been collected."""

from __future__ import annotations

from freight.application.ports import AuditLog, BookingStore, Clock
from freight.domain.invoices import Invoice, invoice_for
from freight.domain.quotes import PricingData


class InvoiceService:
    def __init__(
        self,
        bookings: BookingStore,
        pricing: PricingData,
        clock: Clock,
        audit: AuditLog,
    ) -> None:
        self._bookings = bookings
        self._pricing = pricing
        self._clock = clock
        self._audit = audit

    def invoice(self, booking_number: str) -> Invoice:
        booking = self._bookings.get(booking_number)
        invoice = invoice_for(booking, self._clock.today(), self._pricing.parameters)
        self._audit.record(
            "invoice.issued",
            invoice=invoice.number,
            booking=booking_number,
            gross=invoice.gross.format(),
        )
        return invoice
