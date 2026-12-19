"""Parcels and the weight they are billed at."""

from __future__ import annotations

from dataclasses import dataclass

from freight.domain.errors import InvalidParcel

MAX_WEIGHT_G = 70_000
MAX_SIDE_MM = 2_700
MAX_GIRTH_MM = 4_000
VOLUMETRIC_DIVISOR = 5_000  # cubic centimetres per kilogram


@dataclass(frozen=True)
class Parcel:
    weight_g: int
    length_mm: int
    width_mm: int
    height_mm: int

    def __post_init__(self) -> None:
        sides = (self.length_mm, self.width_mm, self.height_mm)
        if self.weight_g <= 0 or min(sides) <= 0:
            raise InvalidParcel("weight and every side must be positive")
        if self.weight_g > MAX_WEIGHT_G:
            raise InvalidParcel(f"heavier than {MAX_WEIGHT_G // 1000} kg")
        if self.longest_side_mm > MAX_SIDE_MM:
            raise InvalidParcel(f"longest side over {MAX_SIDE_MM} mm")
        if self.girth_mm > MAX_GIRTH_MM:
            raise InvalidParcel(f"length plus girth over {MAX_GIRTH_MM} mm")

    @property
    def sides_mm(self) -> tuple[int, int, int]:
        """The three sides, longest first."""
        longest, middle, shortest = sorted(
            (self.length_mm, self.width_mm, self.height_mm), reverse=True
        )
        return longest, middle, shortest

    @property
    def longest_side_mm(self) -> int:
        return self.sides_mm[0]

    @property
    def girth_mm(self) -> int:
        """Longest side plus twice the other two, the carrier's size measure."""
        longest, middle, shortest = self.sides_mm
        return longest + 2 * (middle + shortest)

    @property
    def volumetric_weight_g(self) -> int:
        """Weight the parcel's volume counts as, rounded up to the gram."""
        cubic_mm = self.length_mm * self.width_mm * self.height_mm
        # cubic mm -> cubic cm is /1000; cm3 / divisor is kg; kg -> g is *1000.
        return -(-cubic_mm // VOLUMETRIC_DIVISOR)

    @property
    def billable_weight_g(self) -> int:
        """The greater of the actual and the volumetric weight."""
        return max(self.weight_g, self.volumetric_weight_g)
