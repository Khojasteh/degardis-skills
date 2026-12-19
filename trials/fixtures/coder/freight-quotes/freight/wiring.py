"""The composition root: the one place that knows which adapter fills which port."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path

from freight.adapters import csv_data, sqlite_store
from freight.adapters.clock import SystemClock
from freight.adapters.memory import InMemoryBookings, InMemoryCustomers, InMemoryQuotes, MemoryAudit
from freight.application.booking import BookingService
from freight.application.invoicing import InvoiceService
from freight.application.ports import AuditLog, Clock
from freight.application.quoting import QuoteService
from freight.application.tracking import TrackingService

DEFAULT_DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@dataclass(frozen=True)
class Services:
    quotes: QuoteService
    bookings: BookingService
    invoices: InvoiceService
    tracking: TrackingService
    connection: sqlite3.Connection | None = None

    def close(self) -> None:
        """Release the database, if these services were wired to one."""
        if self.connection is not None:
            self.connection.close()


def build_services(
    data_dir: Path = DEFAULT_DATA_DIR,
    database: str | None = None,
    clock: Clock | None = None,
    audit: AuditLog | None = None,
) -> Services:
    """Wire the use cases. Without ``database`` everything is kept in memory."""
    clock = clock or SystemClock()
    audit = audit or MemoryAudit()
    pricing = csv_data.load_pricing(data_dir)
    customers = InMemoryCustomers(csv_data.load_customers(data_dir / csv_data.CUSTOMERS_FILE))

    connection = None
    if database is None:
        quote_store = InMemoryQuotes()
        booking_store = InMemoryBookings()
    else:
        connection = sqlite_store.connect(database)
        quote_store = sqlite_store.SqliteQuotes(connection)
        booking_store = sqlite_store.SqliteBookings(connection)

    return Services(
        quotes=QuoteService(pricing, customers, quote_store, clock, audit),
        bookings=BookingService(quote_store, booking_store, clock, audit),
        invoices=InvoiceService(booking_store, pricing, clock, audit),
        tracking=TrackingService(booking_store, clock, audit),
        connection=connection,
    )
