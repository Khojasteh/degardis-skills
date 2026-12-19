"""Surcharges: every price component other than base freight and discount.

A surcharge is a rule in ``RULES``. A rule looks at the shipment and either
returns the amount it adds or returns nothing. The quote is built by asking
every rule in turn, so a surcharge that is not a rule here does not exist.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from freight.domain.addresses import Address
from freight.domain.customers import Customer
from freight.domain.lines import PriceLine
from freight.domain.money import Money, percent_of
from freight.domain.parameters import ParameterTable
from freight.domain.parcels import Parcel


@dataclass(frozen=True)
class SurchargeContext:
    """What a rule may look at when it decides its amount."""

    parcel: Parcel
    destination: Address
    service: str
    customer: Customer
    base: Money
    discounted_base: Money
    parameters: ParameterTable


class SurchargeRule(Protocol):
    kind: str
    label: str

    def amount(self, context: SurchargeContext) -> Money | None:
        """The amount this rule adds, or ``None`` when it does not apply."""


class FuelSurcharge:
    """A percentage of what the customer pays for freight after discount."""

    kind = "fuel"
    label = "Fuel surcharge"

    def amount(self, context: SurchargeContext) -> Money | None:
        if context.customer.is_flat:
            return None
        percent = context.parameters.decimal(self.kind, "percent")
        return percent_of(context.discounted_base, percent)


class ResidentialSurcharge:
    """A fixed amount for delivery to a home address."""

    kind = "residential"
    label = "Residential delivery"

    def amount(self, context: SurchargeContext) -> Money | None:
        if not context.destination.residential:
            return None
        return context.parameters.money(self.kind, "amount_cents")


class OversizeSurcharge:
    """A fixed amount for a parcel too long for the sorting belt."""

    kind = "oversize"
    label = "Oversize handling"

    def amount(self, context: SurchargeContext) -> Money | None:
        limit = context.parameters.integer(self.kind, "longest_side_mm")
        if context.parcel.longest_side_mm <= limit:
            return None
        return context.parameters.money(self.kind, "amount_cents")


RULES: tuple[SurchargeRule, ...] = (
    FuelSurcharge(),
    ResidentialSurcharge(),
    OversizeSurcharge(),
)


def surcharge_lines(context: SurchargeContext) -> list[PriceLine]:
    """One line for every rule that applies, in the order of ``RULES``."""
    lines = []
    for rule in RULES:
        amount = rule.amount(context)
        if amount is None or amount.is_zero:
            continue
        lines.append(PriceLine(rule.kind, rule.label, amount))
    return lines
