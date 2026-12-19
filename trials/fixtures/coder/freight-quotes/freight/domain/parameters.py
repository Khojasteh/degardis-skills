"""Commercial parameters: the figures the business sets and changes.

Nothing in the code holds a price, a percentage, or a date of its own. The
figures are loaded once at start-up and reach the rules through this table.
"""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
from typing import Mapping

from freight.domain.money import Money


class MissingParameter(KeyError):
    """A rule asked for a parameter the data does not define."""


class ParameterTable:
    """Values keyed by the thing they belong to and the parameter's name."""

    def __init__(self, values: Mapping[tuple[str, str], str]) -> None:
        self._values = dict(values)

    def __len__(self) -> int:
        return len(self._values)

    def has(self, owner: str, name: str) -> bool:
        return (owner, name) in self._values

    def text(self, owner: str, name: str) -> str:
        try:
            return self._values[(owner, name)]
        except KeyError:
            raise MissingParameter(f"{owner}.{name}") from None

    def decimal(self, owner: str, name: str) -> Decimal:
        raw = self.text(owner, name)
        try:
            return Decimal(raw)
        except InvalidOperation:
            raise ValueError(f"{owner}.{name} is not a number: {raw!r}") from None

    def integer(self, owner: str, name: str) -> int:
        value = self.decimal(owner, name)
        if value != value.to_integral_value():
            raise ValueError(f"{owner}.{name} is not a whole number: {value}")
        return int(value)

    def money(self, owner: str, name: str) -> Money:
        """A parameter given in cents."""
        return Money(self.integer(owner, name))
