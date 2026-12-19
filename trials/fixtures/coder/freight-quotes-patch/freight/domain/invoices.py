"""Invoices: what finance books for a shipment once it has been collected."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from freight.domain.bookings import BOOKED, CANCELLED, Booking
from freight.domain.errors import InvalidTransition, UnmappedLine
from freight.domain.money import Money, percent_of, total
from freight.domain.parameters import ParameterTable

# Ledger account per price line kind, as agreed with finance.
LINE_ACCOUNTS: dict[str, str] = {
    "base": "4000",
    "discount": "4010",
    "fuel": "4100",
    "residential": "4110",
    "oversize": "4120",
}


@dataclass(frozen=True)
class InvoiceLine:
    account: str
    description: str
    net: Money


@dataclass(frozen=True)
class Invoice:
    number: str
    booking_number: str
    issued_on: date
    due_on: date
    lines: tuple[InvoiceLine, ...]
    net: Money
    vat: Money

    @property
    def gross(self) -> Money:
        return self.net + self.vat


def invoice_number(booking_number: str) -> str:
    """``FQ-2026-000042`` is invoiced as ``INV-2026-000042``."""
    prefix, _, rest = booking_number.partition("-")
    if prefix != "FQ" or not rest:
        raise ValueError(f"not a booking number: {booking_number!r}")
    return f"INV-{rest}"


def invoice_for(booking: Booking, issued_on: date, parameters: ParameterTable) -> Invoice:
    """Invoice a collected shipment: one invoice line per price line, plus VAT."""
    if booking.status in (BOOKED, CANCELLED):
        raise InvalidTransition(f"{booking.number} is {booking.status}; nothing to invoice")

    lines = []
    for line in booking.quote.lines:
        account = LINE_ACCOUNTS.get(line.kind)
        if account is None:
            raise UnmappedLine(f"no ledger account for line kind {line.kind!r}")
        lines.append(InvoiceLine(account=account, description=line.label, net=line.amount))

    net = total(line.net for line in lines)
    vat = percent_of(net, parameters.decimal("vat", "percent"))
    due_on = issued_on + timedelta(days=parameters.integer("invoice", "payment_days"))
    return Invoice(
        number=invoice_number(booking.number),
        booking_number=booking.number,
        issued_on=issued_on,
        due_on=due_on,
        lines=tuple(lines),
        net=net,
        vat=vat,
    )
