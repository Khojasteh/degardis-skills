"""Customers and the commercial terms they ship under."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

STANDARD_TIER = "standard"
CONTRACT_TIER = "contract"
FLAT_TIER = "flat"
TIERS = (STANDARD_TIER, CONTRACT_TIER, FLAT_TIER)


@dataclass(frozen=True)
class Customer:
    """A shipper.

    ``standard`` customers pay list price. ``contract`` customers have a
    negotiated discount on base freight. ``flat`` customers pay an all-in
    price: their discount is negotiated like a contract customer's, and the
    surcharges that follow the market are not passed on to them.
    """

    customer_id: str
    name: str
    tier: str = STANDARD_TIER
    discount_percent: Decimal = Decimal(0)

    def __post_init__(self) -> None:
        if self.tier not in TIERS:
            raise ValueError(f"unknown tier {self.tier!r}")
        if not Decimal(0) <= self.discount_percent <= Decimal(50):
            raise ValueError("discount must be between 0 and 50 percent")
        if self.tier == STANDARD_TIER and self.discount_percent != 0:
            raise ValueError("standard customers have no discount")

    @property
    def is_flat(self) -> bool:
        return self.tier == FLAT_TIER


WALK_IN = Customer(customer_id="walk-in", name="Walk-in customer")
