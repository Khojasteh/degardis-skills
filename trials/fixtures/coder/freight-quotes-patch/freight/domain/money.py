"""Amounts of money, held as whole cents so that sums never drift."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from typing import Iterable

CURRENCY = "EUR"


@dataclass(frozen=True, order=True)
class Money:
    """An amount in cents. Negative amounts are credits."""

    cents: int

    def __post_init__(self) -> None:
        if not isinstance(self.cents, int) or isinstance(self.cents, bool):
            raise TypeError("Money holds whole cents")

    def __add__(self, other: "Money") -> "Money":
        return Money(self.cents + other.cents)

    def __sub__(self, other: "Money") -> "Money":
        return Money(self.cents - other.cents)

    def __neg__(self) -> "Money":
        return Money(-self.cents)

    @property
    def is_zero(self) -> bool:
        return self.cents == 0

    def format(self) -> str:
        """The amount as text, for example ``-12.40``."""
        sign = "-" if self.cents < 0 else ""
        whole, part = divmod(abs(self.cents), 100)
        return f"{sign}{whole}.{part:02d}"


ZERO = Money(0)


def percent_of(amount: Money, percent: Decimal) -> Money:
    """``percent`` percent of ``amount``, rounded half up to the cent."""
    exact = Decimal(amount.cents) * Decimal(percent) / Decimal(100)
    return Money(int(exact.quantize(Decimal(1), rounding=ROUND_HALF_UP)))


def total(amounts: Iterable[Money]) -> Money:
    result = ZERO
    for amount in amounts:
        result = result + amount
    return result


def parse_amount(text: str) -> Money:
    """Read ``12.40`` or ``12`` as an amount. Anything else is an error."""
    value = Decimal(text.strip())
    cents = value * 100
    if cents != cents.to_integral_value():
        raise ValueError(f"more than two decimals in amount {text!r}")
    return Money(int(cents))
