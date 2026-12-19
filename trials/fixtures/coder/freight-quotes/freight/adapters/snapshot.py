"""Quotes and bookings as plain dictionaries, for storage as JSON.

A stored quote is a snapshot: it keeps the lines and amounts it was issued
with, whatever the rate card says later.
"""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Any

from freight.domain.addresses import Address
from freight.domain.bookings import Booking
from freight.domain.customers import Customer
from freight.domain.lines import PriceLine
from freight.domain.money import Money
from freight.domain.parcels import Parcel
from freight.domain.quotes import Quote, QuoteRequest
from freight.domain.tracking import TrackingEvent


def quote_to_dict(quote: Quote) -> dict[str, Any]:
    request = quote.request
    return {
        "origin": request.origin.postcode,
        "destination": request.destination.postcode,
        "residential": request.destination.residential,
        "parcel": {
            "weight_g": request.parcel.weight_g,
            "length_mm": request.parcel.length_mm,
            "width_mm": request.parcel.width_mm,
            "height_mm": request.parcel.height_mm,
        },
        "service": request.service,
        "ship_date": request.ship_date.isoformat(),
        "customer": {
            "customer_id": request.customer.customer_id,
            "name": request.customer.name,
            "tier": request.customer.tier,
            "discount_percent": str(request.customer.discount_percent),
        },
        "zone": quote.zone,
        "lines": [
            {"kind": line.kind, "label": line.label, "cents": line.amount.cents}
            for line in quote.lines
        ],
        "valid_until": quote.valid_until.isoformat(),
    }


def quote_from_dict(data: dict[str, Any]) -> Quote:
    customer = data["customer"]
    request = QuoteRequest(
        origin=Address(data["origin"]),
        destination=Address(data["destination"], residential=data["residential"]),
        parcel=Parcel(**data["parcel"]),
        service=data["service"],
        ship_date=date.fromisoformat(data["ship_date"]),
        customer=Customer(
            customer_id=customer["customer_id"],
            name=customer["name"],
            tier=customer["tier"],
            discount_percent=Decimal(customer["discount_percent"]),
        ),
    )
    return Quote(
        request=request,
        zone=data["zone"],
        lines=tuple(
            PriceLine(line["kind"], line["label"], Money(line["cents"])) for line in data["lines"]
        ),
        valid_until=date.fromisoformat(data["valid_until"]),
    )


def booking_to_dict(booking: Booking) -> dict[str, Any]:
    return {
        "number": booking.number,
        "status": booking.status,
        "booked_on": booking.booked_on.isoformat(),
        "quote": quote_to_dict(booking.quote),
    }


def booking_from_dict(data: dict[str, Any]) -> Booking:
    return Booking(
        number=data["number"],
        quote=quote_from_dict(data["quote"]),
        status=data["status"],
        booked_on=date.fromisoformat(data["booked_on"]),
    )


def event_to_dict(event: TrackingEvent) -> dict[str, Any]:
    return {
        "booking_number": event.booking_number,
        "code": event.code,
        "at": event.at.isoformat(),
        "location": event.location,
    }


def event_from_dict(data: dict[str, Any]) -> TrackingEvent:
    return TrackingEvent(
        booking_number=data["booking_number"],
        code=data["code"],
        at=datetime.fromisoformat(data["at"]),
        location=data["location"],
    )
