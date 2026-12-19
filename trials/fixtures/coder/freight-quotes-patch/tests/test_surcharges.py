import unittest
from dataclasses import fields

from freight.domain.addresses import Address
from freight.domain.customers import WALK_IN
from freight.domain.money import Money
from freight.domain.parcels import Parcel
from freight.domain.rates import STANDARD
from freight.domain.surcharges import (
    RULES,
    FuelSurcharge,
    OversizeSurcharge,
    ResidentialSurcharge,
    SurchargeContext,
    surcharge_lines,
)
from tests.support import CONTRACT, EINDHOVEN, FLAT, make_pricing, small_parcel


def context(**overrides) -> SurchargeContext:
    values = {
        "parcel": small_parcel(),
        "destination": Address(EINDHOVEN),
        "service": STANDARD,
        "customer": WALK_IN,
        "base": Money(1244),
        "discounted_base": Money(1244),
        "parameters": make_pricing().parameters,
    }
    values.update(overrides)
    return SurchargeContext(**values)


class FuelSurchargeTest(unittest.TestCase):
    def test_is_a_percentage_of_freight_after_discount(self):
        amount = FuelSurcharge().amount(context(customer=CONTRACT, discounted_base=Money(1120)))
        self.assertEqual(amount, Money(73))

    def test_flat_customers_do_not_pay_it(self):
        self.assertIsNone(FuelSurcharge().amount(context(customer=FLAT, discounted_base=Money(1057))))


class ResidentialSurchargeTest(unittest.TestCase):
    def test_applies_to_home_addresses_only(self):
        rule = ResidentialSurcharge()
        self.assertIsNone(rule.amount(context()))
        home = context(destination=Address(EINDHOVEN, residential=True))
        self.assertEqual(rule.amount(home), Money(350))


class OversizeSurchargeTest(unittest.TestCase):
    def test_starts_just_over_the_belt_limit(self):
        rule = OversizeSurcharge()
        at_limit = context(parcel=Parcel(3_000, 1_200, 200, 200))
        over_limit = context(parcel=Parcel(3_000, 1_201, 200, 200))
        self.assertIsNone(rule.amount(at_limit))
        self.assertEqual(rule.amount(over_limit), Money(1500))


class RegistryTest(unittest.TestCase):
    def test_the_registry_holds_fuel_residential_and_oversize(self):
        self.assertEqual(len(RULES), 3)
        self.assertEqual([rule.kind for rule in RULES], ["fuel", "residential", "oversize"])
        self.assertEqual(
            [type(rule) for rule in RULES],
            [FuelSurcharge, ResidentialSurcharge, OversizeSurcharge],
        )

    def test_the_context_has_these_seven_fields(self):
        self.assertEqual(
            [field.name for field in fields(SurchargeContext)],
            ["parcel", "destination", "service", "customer", "base", "discounted_base", "parameters"],
        )

    def test_lines_follow_the_registry_and_skip_rules_that_do_not_apply(self):
        home_oversize = context(
            parcel=Parcel(3_000, 1_500, 200, 200),
            destination=Address(EINDHOVEN, residential=True),
        )
        self.assertEqual(
            [(line.kind, line.amount) for line in surcharge_lines(home_oversize)],
            [("fuel", Money(81)), ("residential", Money(350)), ("oversize", Money(1500))],
        )
        self.assertEqual([line.kind for line in surcharge_lines(context())], ["fuel"])
