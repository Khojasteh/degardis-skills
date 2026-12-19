"""Errors the domain raises. Each one names a rule a caller broke."""


class DomainError(Exception):
    """Base class for every rule violation the domain reports."""


class InvalidParcel(DomainError):
    """The parcel is outside what the network carries."""


class InvalidAddress(DomainError):
    """The postcode or country cannot be used for routing."""


class UnknownZone(DomainError):
    """No zone covers the origin and destination."""


class NoRate(DomainError):
    """The rate card has no price for this zone, service, and weight."""


class UnknownCustomer(DomainError):
    """No customer has this identifier."""


class InvalidShipDate(DomainError):
    """The ship date is in the past, too far ahead, or not a working day."""


class QuoteExpired(DomainError):
    """The quote is past its last day of validity."""


class InvalidTransition(DomainError):
    """The booking cannot move from its current status to the requested one."""


class UnmappedLine(DomainError):
    """A price line has no ledger account, so it cannot be invoiced."""


class InvalidTrackingEvent(DomainError):
    """The tracking event does not fit the booking's history."""
