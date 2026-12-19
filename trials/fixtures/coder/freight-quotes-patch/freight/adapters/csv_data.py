"""Loading the data files: zones, rates, parameters, holidays, and customers.

The commercial team edits these files. Each loader checks the header and
names the file and line of the first row it cannot read.
"""

from __future__ import annotations

import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Iterator

from freight.domain.calendar import BusinessCalendar
from freight.domain.customers import Customer
from freight.domain.money import Money
from freight.domain.parameters import ParameterTable
from freight.domain.quotes import PricingData
from freight.domain.rates import SERVICES, RateBand, RateCard
from freight.domain.zones import ZoneRow, ZoneTable

ZONES_FILE = "zones.csv"
RATES_FILE = "rates.csv"
PARAMETERS_FILE = "parameters.csv"
HOLIDAYS_FILE = "holidays.csv"
CUSTOMERS_FILE = "customers.csv"


class DataFileError(ValueError):
    """A data file has a wrong header or a row that cannot be read."""


def _rows(path: Path, header: tuple[str, ...]) -> Iterator[tuple[int, dict[str, str]]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if tuple(reader.fieldnames or ()) != header:
            raise DataFileError(f"{path.name}: expected header {','.join(header)}")
        for row in reader:
            if not any((value or "").strip() for value in row.values()):
                continue
            yield reader.line_num, {key: (value or "").strip() for key, value in row.items()}


def _fail(path: Path, line: int, problem: str) -> DataFileError:
    return DataFileError(f"{path.name}, line {line}: {problem}")


def load_zones(path: Path) -> ZoneTable:
    rows = []
    for line, row in _rows(path, ("origin_prefix", "destination_prefix", "zone")):
        prefixes = (row["origin_prefix"], row["destination_prefix"])
        if not all(prefix.isdigit() and 1 <= len(prefix) <= 4 for prefix in prefixes):
            raise _fail(path, line, "prefixes are one to four digits")
        if not row["zone"]:
            raise _fail(path, line, "zone is empty")
        rows.append(ZoneRow(prefixes[0], prefixes[1], row["zone"]))
    return ZoneTable(rows)


def load_rates(path: Path) -> RateCard:
    bands = []
    for line, row in _rows(path, ("zone", "service", "max_weight_g", "price_cents")):
        if row["service"] not in SERVICES:
            raise _fail(path, line, f"unknown service {row['service']!r}")
        try:
            max_weight = int(row["max_weight_g"])
            price = int(row["price_cents"])
        except ValueError:
            raise _fail(path, line, "weight and price are whole numbers") from None
        if max_weight <= 0 or price <= 0:
            raise _fail(path, line, "weight and price are positive")
        bands.append(RateBand(row["zone"], row["service"], max_weight, Money(price)))
    return RateCard(bands)


def load_parameters(path: Path) -> ParameterTable:
    values: dict[tuple[str, str], str] = {}
    for line, row in _rows(path, ("owner", "parameter", "value")):
        key = (row["owner"], row["parameter"])
        if not all(key) or not row["value"]:
            raise _fail(path, line, "owner, parameter, and value are all required")
        if key in values:
            raise _fail(path, line, f"{key[0]}.{key[1]} is defined twice")
        values[key] = row["value"]
    return ParameterTable(values)


def load_holidays(path: Path) -> BusinessCalendar:
    days = []
    for line, row in _rows(path, ("date", "name")):
        try:
            days.append(date.fromisoformat(row["date"]))
        except ValueError:
            raise _fail(path, line, f"not a date: {row['date']!r}") from None
    return BusinessCalendar(days)


def load_customers(path: Path) -> list[Customer]:
    customers = []
    for line, row in _rows(path, ("customer_id", "name", "tier", "discount_percent")):
        try:
            customers.append(
                Customer(
                    customer_id=row["customer_id"],
                    name=row["name"],
                    tier=row["tier"],
                    discount_percent=Decimal(row["discount_percent"] or "0"),
                )
            )
        except (ValueError, InvalidOperation) as error:
            raise _fail(path, line, str(error)) from None
    return customers


def load_pricing(data_dir: Path) -> PricingData:
    """Everything pricing depends on, from one data directory."""
    return PricingData(
        zones=load_zones(data_dir / ZONES_FILE),
        rates=load_rates(data_dir / RATES_FILE),
        parameters=load_parameters(data_dir / PARAMETERS_FILE),
        calendar=load_holidays(data_dir / HOLIDAYS_FILE),
    )
