"""Plain inputs and results of the use cases."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from freight.domain.quotes import Quote
from freight.domain.rates import STANDARD


@dataclass(frozen=True)
class QuoteInput:
    """What a caller supplies to get a price.

    ``ship_date`` may be left out, in which case the parcel ships on the next
    working day. ``customer_id`` may be left out for a walk-in customer.
    """

    origin_postcode: str
    destination_postcode: str
    weight_g: int
    length_mm: int
    width_mm: int
    height_mm: int
    service: str = STANDARD
    residential: bool = False
    ship_date: date | None = None
    customer_id: str | None = None


@dataclass(frozen=True)
class QuoteResult:
    quote_id: str
    quote: Quote
