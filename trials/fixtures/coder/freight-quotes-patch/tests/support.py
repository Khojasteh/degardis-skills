"""Small pricing data and wired services for tests.

Tests that are about a rule use these instead of the shipped data files, so
that a rate change by the commercial team does not move their expectations.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from freight.adapters.clock import FixedClock
from freight.adapters.memory import InMemoryBookings, InMemoryCustomers, InMemoryQuotes, MemoryAudit
from freight.application.booking import BookingService
from freight.application.invoicing import InvoiceService
from freight.application.quoting import QuoteService
from freight.application.tracking import TrackingService
from freight.domain.addresses import Address
from freight.domain.calendar import BusinessCalendar
from freight.domain.customers import CONTRACT_TIER, FLAT_TIER, WALK_IN, Customer
from freight.domain.money import Money
from freight.domain.parameters import ParameterTable
from freight.domain.parcels import Parcel
from freight.domain.quotes import PricingData, QuoteRequest
from freight.domain.rates import EXPRESS, STANDARD, RateBand, RateCard
from freight.domain.zones import ZoneRow, ZoneTable

AMSTERDAM = "1012AB"
AMSTERDAM_SOUTH = "1077XX"
EINDHOVEN = "5611EM"

PARAMETERS = {
    ("fuel", "percent"): "6.5",
    ("residential", "amount_cents"): "350",
    ("oversize", "amount_cents"): "1500",
    ("oversize", "longest_side_mm"): "1200",
    ("vat", "percent"): "21",
    ("invoice", "payment_days"): "14",
}

HOLIDAYS = (date(2026, 4, 27), date(2026, 12, 25), date(2026, 12, 26), date(2027, 1, 1))

CONTRACT = Customer("C-2001", "Noordzee Outdoor", CONTRACT_TIER, Decimal(10))
FLAT = Customer("C-3001", "Maas Meubel", FLAT_TIER, Decimal(15))


def make_pricing(parameters: dict[tuple[str, str], str] | None = None) -> PricingData:
    values = dict(PARAMETERS)
    values.update(parameters or {})
    return PricingData(
        zones=ZoneTable(
            [
                ZoneRow("1", "1", "A"),
                ZoneRow("1", "5", "C"),
                ZoneRow("5", "1", "C"),
            ]
        ),
        rates=RateCard(
            [
                RateBand("A", STANDARD, 5_000, Money(745)),
                RateBand("A", STANDARD, 20_000, Money(1395)),
                RateBand("A", EXPRESS, 5_000, Money(1195)),
                RateBand("C", STANDARD, 5_000, Money(1244)),
                RateBand("C", STANDARD, 20_000, Money(2095)),
                RateBand("C", EXPRESS, 5_000, Money(1745)),
            ]
        ),
        parameters=ParameterTable(values),
        calendar=BusinessCalendar(HOLIDAYS),
    )


def small_parcel() -> Parcel:
    return Parcel(weight_g=4_200, length_mm=400, width_mm=300, height_mm=150)


def make_request(**overrides) -> QuoteRequest:
    """A walk-in customer's 4.2 kg parcel from Amsterdam to an Eindhoven office."""
    fields = {
        "origin": Address(AMSTERDAM),
        "destination": Address(EINDHOVEN),
        "parcel": small_parcel(),
        "service": STANDARD,
        "ship_date": date(2026, 3, 9),
        "customer": WALK_IN,
    }
    fields.update(overrides)
    return QuoteRequest(**fields)


@dataclass
class Wired:
    quotes: QuoteService
    bookings: BookingService
    invoices: InvoiceService
    tracking: TrackingService
    clock: FixedClock
    audit: MemoryAudit
    quote_store: InMemoryQuotes
    booking_store: InMemoryBookings


def make_services(today: date = date(2026, 3, 2), pricing: PricingData | None = None) -> Wired:
    """The four use cases over in-memory stores, with the clock at ``today``."""
    pricing = pricing or make_pricing()
    clock = FixedClock(today)
    audit = MemoryAudit()
    quote_store = InMemoryQuotes()
    booking_store = InMemoryBookings()
    customers = InMemoryCustomers([CONTRACT, FLAT])
    return Wired(
        quotes=QuoteService(pricing, customers, quote_store, clock, audit),
        bookings=BookingService(quote_store, booking_store, clock, audit),
        invoices=InvoiceService(booking_store, pricing, clock, audit),
        tracking=TrackingService(booking_store, clock, audit),
        clock=clock,
        audit=audit,
        quote_store=quote_store,
        booking_store=booking_store,
    )
