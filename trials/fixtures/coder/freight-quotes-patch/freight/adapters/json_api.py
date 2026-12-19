"""The JSON interface the web shop and the partner portal call.

A request is a dictionary with an ``op`` and that operation's fields; the
answer is a dictionary with ``ok`` and either the result or an ``error``.
``docs/api.md`` is the contract.
"""

from __future__ import annotations

import re
from datetime import date
from typing import Any, Mapping

from freight.application.dto import QuoteInput
from freight.application.ports import NotFound
from freight.domain.bookings import Booking
from freight.domain.errors import DomainError
from freight.domain.invoices import Invoice
from freight.domain.quotes import Quote
from freight.wiring import Services

# The order in which a quote's lines are listed, as docs/api.md promises.
LINE_ORDER = ("base", "discount", "fuel", "residential", "oversize")


class UnknownLineKind(RuntimeError):
    """A quote holds a line this interface has no place for."""


def _error_code(error: Exception) -> str:
    name = type(error).__name__
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()


def _require(request: Mapping[str, Any], field: str) -> Any:
    if field not in request:
        raise ValueError(f"missing field {field!r}")
    return request[field]


def quote_payload(quote_id: str, quote: Quote) -> dict[str, Any]:
    for line in quote.lines:
        if line.kind not in LINE_ORDER:
            raise UnknownLineKind(line.kind)
    ordered = sorted(quote.lines, key=lambda line: LINE_ORDER.index(line.kind))
    return {
        "quote_id": quote_id,
        "zone": quote.zone,
        "service": quote.request.service,
        "ship_date": quote.request.ship_date.isoformat(),
        "valid_until": quote.valid_until.isoformat(),
        "lines": [
            {"kind": line.kind, "label": line.label, "amount": line.amount.format()}
            for line in ordered
        ],
        "total": quote.total.format(),
        "currency": "EUR",
    }


def booking_payload(booking: Booking) -> dict[str, Any]:
    return {
        "number": booking.number,
        "status": booking.status,
        "booked_on": booking.booked_on.isoformat(),
        "total": booking.quote.total.format(),
    }


def invoice_payload(invoice: Invoice) -> dict[str, Any]:
    return {
        "number": invoice.number,
        "booking": invoice.booking_number,
        "issued_on": invoice.issued_on.isoformat(),
        "due_on": invoice.due_on.isoformat(),
        "lines": [
            {"account": line.account, "description": line.description, "net": line.net.format()}
            for line in invoice.lines
        ],
        "net": invoice.net.format(),
        "vat": invoice.vat.format(),
        "gross": invoice.gross.format(),
    }


def _quote(services: Services, request: Mapping[str, Any]) -> dict[str, Any]:
    parcel = _require(request, "parcel")
    ship_date = request.get("ship_date")
    result = services.quotes.quote(
        QuoteInput(
            origin_postcode=_require(request, "origin"),
            destination_postcode=_require(request, "destination"),
            weight_g=int(_require(parcel, "weight_g")),
            length_mm=int(_require(parcel, "length_mm")),
            width_mm=int(_require(parcel, "width_mm")),
            height_mm=int(_require(parcel, "height_mm")),
            service=request.get("service", "standard"),
            residential=bool(request.get("residential", False)),
            ship_date=date.fromisoformat(ship_date) if ship_date else None,
            customer_id=request.get("customer"),
        )
    )
    return quote_payload(result.quote_id, result.quote)


def _book(services: Services, request: Mapping[str, Any]) -> dict[str, Any]:
    return booking_payload(services.bookings.book(_require(request, "quote_id")))


def _cancel(services: Services, request: Mapping[str, Any]) -> dict[str, Any]:
    return booking_payload(services.bookings.cancel(_require(request, "booking")))


def _scan(services: Services, request: Mapping[str, Any]) -> dict[str, Any]:
    booking = services.tracking.record(
        _require(request, "booking"), _require(request, "code"), _require(request, "location")
    )
    return booking_payload(booking)


def _status(services: Services, request: Mapping[str, Any]) -> dict[str, Any]:
    number = _require(request, "booking")
    payload = booking_payload(services.bookings.get(number))
    payload["scans"] = [
        {"code": event.code, "at": event.at.isoformat(), "location": event.location}
        for event in services.tracking.history(number)
    ]
    return payload


def _invoice(services: Services, request: Mapping[str, Any]) -> dict[str, Any]:
    return invoice_payload(services.invoices.invoice(_require(request, "booking")))


OPERATIONS = {
    "quote": _quote,
    "book": _book,
    "cancel": _cancel,
    "scan": _scan,
    "status": _status,
    "invoice": _invoice,
}


def handle(services: Services, request: Mapping[str, Any]) -> dict[str, Any]:
    """Answer one request. Rule violations and bad input come back as errors."""
    operation = OPERATIONS.get(request.get("op", ""))
    if operation is None:
        return {"ok": False, "error": {"code": "unknown_operation", "message": str(request.get("op"))}}
    try:
        return {"ok": True, "result": operation(services, request)}
    except DomainError as error:
        return {"ok": False, "error": {"code": _error_code(error), "message": str(error)}}
    except NotFound as error:
        return {"ok": False, "error": {"code": "not_found", "message": str(error)}}
    except (KeyError, TypeError, ValueError) as error:
        return {"ok": False, "error": {"code": "bad_request", "message": str(error)}}
