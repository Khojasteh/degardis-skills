"""Price lines: the parts a quote's total is made of."""

from __future__ import annotations

from dataclasses import dataclass

from freight.domain.money import Money

BASE = "base"
DISCOUNT = "discount"


@dataclass(frozen=True)
class PriceLine:
    """One component of a price. ``kind`` identifies it to every consumer."""

    kind: str
    label: str
    amount: Money
