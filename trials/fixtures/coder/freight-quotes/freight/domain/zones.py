"""Zones: how far a parcel travels, as the rate card counts distance."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from freight.domain.addresses import Address
from freight.domain.errors import UnknownZone


@dataclass(frozen=True)
class ZoneRow:
    """Shipments from ``origin_prefix`` areas to ``destination_prefix`` areas."""

    origin_prefix: str
    destination_prefix: str
    zone: str

    def covers(self, origin: Address, destination: Address) -> bool:
        return origin.area.startswith(self.origin_prefix) and destination.area.startswith(
            self.destination_prefix
        )

    @property
    def specificity(self) -> int:
        return len(self.origin_prefix) + len(self.destination_prefix)


class ZoneTable:
    """All zone rows. The most specific row that covers a shipment wins."""

    def __init__(self, rows: Iterable[ZoneRow]) -> None:
        self._rows = tuple(rows)

    def __len__(self) -> int:
        return len(self._rows)

    def zone_for(self, origin: Address, destination: Address) -> str:
        best: ZoneRow | None = None
        for row in self._rows:
            if not row.covers(origin, destination):
                continue
            if best is None or row.specificity > best.specificity:
                best = row
        if best is None:
            raise UnknownZone(f"no zone from {origin.area} to {destination.area}")
        return best.zone
