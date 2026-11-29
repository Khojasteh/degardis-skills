"""Nightly import of accounts migrated from the partner system."""

import csv

from .repository import DuplicateEmail


def import_csv(path, accounts, created_at):
    """Add every row of the CSV at `path` through `accounts`; return (added, skipped).

    A row whose address already has an account is skipped.
    """
    added = skipped = 0
    with open(path, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            try:
                accounts.add(row["email"].strip(), row["name"].strip(), created_at)
            except DuplicateEmail:
                skipped += 1
            else:
                added += 1
    return added, skipped
