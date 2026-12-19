"""Addresses, reduced to what routing and pricing need."""

from __future__ import annotations

from dataclasses import dataclass

from freight.domain.errors import InvalidAddress

SERVED_COUNTRIES = ("NL",)


def normalize_postcode(text: str) -> str:
    """Upper-case a postcode and drop its spaces: ``1012 ab`` -> ``1012AB``."""
    cleaned = "".join(text.split()).upper()
    if len(cleaned) != 6 or not cleaned[:4].isdigit() or not cleaned[4:].isalpha():
        raise InvalidAddress(f"not a postcode: {text!r}")
    if cleaned[0] == "0":
        raise InvalidAddress(f"not a postcode: {text!r}")
    return cleaned


@dataclass(frozen=True)
class Address:
    postcode: str
    residential: bool = False
    country: str = "NL"

    def __post_init__(self) -> None:
        if self.country not in SERVED_COUNTRIES:
            raise InvalidAddress(f"country not served: {self.country!r}")
        object.__setattr__(self, "postcode", normalize_postcode(self.postcode))

    @property
    def area(self) -> str:
        """The four digits of the postcode, which is what zones are keyed on."""
        return self.postcode[:4]
