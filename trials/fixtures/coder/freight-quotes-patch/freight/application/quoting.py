"""Quoting: turn a caller's request into a stored quote."""

from __future__ import annotations

from freight.application.dto import QuoteInput, QuoteResult
from freight.application.ports import AuditLog, Clock, CustomerDirectory, QuoteStore
from freight.domain.addresses import Address
from freight.domain.customers import WALK_IN
from freight.domain.parcels import Parcel
from freight.domain.quotes import (
    VALIDITY_BUSINESS_DAYS,
    PricingData,
    Quote,
    QuoteRequest,
    build_quote,
    check_ship_date,
)


class QuoteService:
    def __init__(
        self,
        pricing: PricingData,
        customers: CustomerDirectory,
        quotes: QuoteStore,
        clock: Clock,
        audit: AuditLog,
    ) -> None:
        self._pricing = pricing
        self._customers = customers
        self._quotes = quotes
        self._clock = clock
        self._audit = audit

    def quote(self, request: QuoteInput) -> QuoteResult:
        today = self._clock.today()
        calendar = self._pricing.calendar
        customer = self._customers.get(request.customer_id) if request.customer_id else WALK_IN

        ship_date = request.ship_date or calendar.next_business_day(today)
        check_ship_date(ship_date, today, calendar)

        quote = build_quote(
            QuoteRequest(
                origin=Address(request.origin_postcode),
                destination=Address(request.destination_postcode, residential=request.residential),
                parcel=Parcel(
                    weight_g=request.weight_g,
                    length_mm=request.length_mm,
                    width_mm=request.width_mm,
                    height_mm=request.height_mm,
                ),
                service=request.service,
                ship_date=ship_date,
                customer=customer,
            ),
            self._pricing,
            valid_until=calendar.add_business_days(today, VALIDITY_BUSINESS_DAYS),
        )
        quote_id = self._quotes.add(quote)
        self._audit.record(
            "quote.created",
            quote_id=quote_id,
            customer=customer.customer_id,
            total=quote.total.format(),
        )
        return QuoteResult(quote_id=quote_id, quote=quote)

    def get(self, quote_id: str) -> Quote:
        return self._quotes.get(quote_id)
