"""Member signup, called by the web handlers."""

import re
from datetime import datetime, timezone

from . import db
from .repository import AccountRepository

_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class InvalidEmail(ValueError):
    """Raised when an address is not a plausible email address."""


def _accounts():
    return AccountRepository(db.shared_connection())


def register(email, name):
    """Create an account and return it; raise InvalidEmail or DuplicateEmail."""
    email = email.strip()
    if not _EMAIL.match(email):
        raise InvalidEmail(email)
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    return _accounts().add(email, name.strip(), created_at)


def find_account(email):
    """Return the account using `email`, or None."""
    return _accounts().get_by_email(email.strip())
