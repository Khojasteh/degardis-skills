"""The rate card: base freight by zone, service, and billable weight."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from freight.domain.errors import NoRate
from freight.domain.money import Money

STANDARD = "standard"
EXPRESS = "express"
SERVICES = (STANDARD, EXPRESS)


@dataclass(frozen=True)
class RateBand:
    """Base freight for parcels up to ``max_weight_g`` in one zone and service."""

    zone: str
    service: str
    max_weight_g: int
    price: Money


class RateCard:
    def __init__(self, bands: Iterable[RateBand]) -> None:
        self._bands = tuple(sorted(bands, key=lambda band: band.max_weight_g))

    def __len__(self) -> int:
        return len(self._bands)

    def base_price(self, zone: str, service: str, billable_weight_g: int) -> Money:
        """The price of the lightest band that still holds the parcel."""
        if service not in SERVICES:
            raise NoRate(f"unknown service {service!r}")
        for band in self._bands:
            if band.zone != zone or band.service != service:
                continue
            if billable_weight_g <= band.max_weight_g:
                return band.price
        raise NoRate(f"no {service} rate in zone {zone} for {billable_weight_g} g")
