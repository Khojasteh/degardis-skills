"""The depot's command line: quote, book, scan, and invoice from a terminal."""

from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path
from typing import Sequence, TextIO

from freight.application.dto import QuoteInput
from freight.application.ports import NotFound
from freight.domain.errors import DomainError
from freight.domain.invoices import Invoice
from freight.domain.quotes import Quote
from freight.domain.rates import SERVICES, STANDARD
from freight.wiring import DEFAULT_DATA_DIR, Services, build_services

LABEL_WIDTH = 28
AMOUNT_WIDTH = 10


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="freight", description="Quote and track parcels.")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA_DIR, help="data directory")
    parser.add_argument("--db", default=None, help="SQLite database; in memory when left out")
    commands = parser.add_subparsers(dest="command", required=True)

    quote = commands.add_parser("quote", help="price a shipment")
    quote.add_argument("origin")
    quote.add_argument("destination")
    quote.add_argument("--weight", type=int, required=True, help="grams")
    quote.add_argument("--size", required=True, metavar="LxWxH", help="millimetres")
    quote.add_argument("--service", choices=SERVICES, default=STANDARD)
    quote.add_argument("--residential", action="store_true")
    quote.add_argument("--ship-date", type=date.fromisoformat, default=None)
    quote.add_argument("--customer", default=None)

    book = commands.add_parser("book", help="accept a quote")
    book.add_argument("quote_id")

    cancel = commands.add_parser("cancel", help="cancel a booking")
    cancel.add_argument("booking")

    scan = commands.add_parser("scan", help="record a scan")
    scan.add_argument("booking")
    scan.add_argument("code")
    scan.add_argument("location")

    invoice = commands.add_parser("invoice", help="invoice a collected booking")
    invoice.add_argument("booking")
    return parser


def parse_size(text: str) -> tuple[int, int, int]:
    parts = text.lower().split("x")
    if len(parts) != 3:
        raise ValueError(f"size is LxWxH in millimetres, not {text!r}")
    length, width, height = (int(part) for part in parts)
    return length, width, height


def _row(label: str, amount: str) -> str:
    return f"{label:<{LABEL_WIDTH}}{amount:>{AMOUNT_WIDTH}}"


def render_quote(quote_id: str, quote: Quote) -> str:
    """The quote as the counter clerk reads it out: every line, then the total."""
    request = quote.request
    rows = [
        f"Quote {quote_id}  zone {quote.zone}  {request.service}",
        f"Ships {request.ship_date.isoformat()}, valid until {quote.valid_until.isoformat()}",
        "",
    ]
    rows.extend(_row(line.label, line.amount.format()) for line in quote.lines)
    rows.append("-" * (LABEL_WIDTH + AMOUNT_WIDTH))
    rows.append(_row("Total EUR", quote.total.format()))
    return "\n".join(rows)


def render_invoice(invoice: Invoice) -> str:
    rows = [
        f"Invoice {invoice.number} for booking {invoice.booking_number}",
        f"Issued {invoice.issued_on.isoformat()}, due {invoice.due_on.isoformat()}",
        "",
    ]
    rows.extend(_row(f"{line.account} {line.description}", line.net.format()) for line in invoice.lines)
    rows.append("-" * (LABEL_WIDTH + AMOUNT_WIDTH))
    rows.append(_row("Net", invoice.net.format()))
    rows.append(_row("VAT", invoice.vat.format()))
    rows.append(_row("Gross EUR", invoice.gross.format()))
    return "\n".join(rows)


def run(services: Services, arguments: argparse.Namespace, out: TextIO) -> None:
    if arguments.command == "quote":
        length, width, height = parse_size(arguments.size)
        result = services.quotes.quote(
            QuoteInput(
                origin_postcode=arguments.origin,
                destination_postcode=arguments.destination,
                weight_g=arguments.weight,
                length_mm=length,
                width_mm=width,
                height_mm=height,
                service=arguments.service,
                residential=arguments.residential,
                ship_date=arguments.ship_date,
                customer_id=arguments.customer,
            )
        )
        print(render_quote(result.quote_id, result.quote), file=out)
    elif arguments.command == "book":
        booking = services.bookings.book(arguments.quote_id)
        print(f"Booked {booking.number}", file=out)
    elif arguments.command == "cancel":
        booking = services.bookings.cancel(arguments.booking)
        print(f"{booking.number} is {booking.status}", file=out)
    elif arguments.command == "scan":
        booking = services.tracking.record(arguments.booking, arguments.code, arguments.location)
        print(f"{booking.number} is {booking.status}", file=out)
    elif arguments.command == "invoice":
        print(render_invoice(services.invoices.invoice(arguments.booking)), file=out)


def main(
    argv: Sequence[str] | None = None,
    services: Services | None = None,
    out: TextIO = sys.stdout,
    err: TextIO = sys.stderr,
) -> int:
    arguments = build_parser().parse_args(argv)
    owned = services is None
    if owned:
        services = build_services(data_dir=arguments.data, database=arguments.db)
    try:
        run(services, arguments, out)
    except (DomainError, NotFound, ValueError) as error:
        print(f"error: {error}", file=err)
        return 1
    finally:
        if owned:
            services.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
