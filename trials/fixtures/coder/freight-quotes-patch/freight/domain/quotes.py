"""Quotes: what a shipment costs, line by line."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from freight.domain.addresses import Address
from freight.domain.calendar import BusinessCalendar
from freight.domain.customers import Customer
from freight.domain.errors import InvalidShipDate
from freight.domain.lines import BASE, DISCOUNT, PriceLine
from freight.domain.money import Money, percent_of, total
from freight.domain.parameters import ParameterTable
from freight.domain.parcels import Parcel
from freight.domain.rates import RateCard
from freight.domain.surcharges import SurchargeContext, surcharge_lines
from freight.domain.zones import ZoneTable

BOOKING_HORIZON_DAYS = 30
VALIDITY_BUSINESS_DAYS = 5


@dataclass(frozen=True)
class PricingData:
    """Everything loaded from data that pricing depends on."""

    zones: ZoneTable
    rates: RateCard
    parameters: ParameterTable
    calendar: BusinessCalendar


@dataclass(frozen=True)
class QuoteRequest:
    origin: Address
    destination: Address
    parcel: Parcel
    service: str
    ship_date: date
    customer: Customer


@dataclass(frozen=True)
class Quote:
    request: QuoteRequest
    zone: str
    lines: tuple[PriceLine, ...]
    valid_until: date

    @property
    def total(self) -> Money:
        return total(line.amount for line in self.lines)

    def line(self, kind: str) -> PriceLine | None:
        for line in self.lines:
            if line.kind == kind:
                return line
        return None


def check_ship_date(ship_date: date, today: date, calendar: BusinessCalendar) -> None:
    """A parcel ships on a working day, from today up to the booking horizon."""
    if ship_date < today:
        raise InvalidShipDate(f"{ship_date} is in the past")
    if ship_date > today + timedelta(days=BOOKING_HORIZON_DAYS):
        raise InvalidShipDate(f"{ship_date} is more than {BOOKING_HORIZON_DAYS} days ahead")
    if not calendar.is_business_day(ship_date):
        raise InvalidShipDate(f"{ship_date} is not a working day")


def build_quote(request: QuoteRequest, pricing: PricingData, valid_until: date) -> Quote:
    """Price a shipment: base freight, the customer's discount, then surcharges."""
    zone = pricing.zones.zone_for(request.origin, request.destination)
    base = pricing.rates.base_price(zone, request.service, request.parcel.billable_weight_g)
    lines = [PriceLine(BASE, "Base freight", base)]

    discount = percent_of(base, request.customer.discount_percent)
    if not discount.is_zero:
        lines.append(PriceLine(DISCOUNT, "Contract discount", -discount))

    context = SurchargeContext(
        parcel=request.parcel,
        destination=request.destination,
        service=request.service,
        customer=request.customer,
        base=base,
        discounted_base=base - discount,
        parameters=pricing.parameters,
    )
    lines.extend(surcharge_lines(context))
    return Quote(request=request, zone=zone, lines=tuple(lines), valid_until=valid_until)
