import unittest
from dataclasses import replace
from datetime import date

from freight.adapters import json_api
from freight.adapters.clock import FixedClock
from freight.domain.lines import PriceLine
from freight.domain.money import Money
from freight.wiring import build_services

PARCEL = {"weight_g": 4200, "length_mm": 400, "width_mm": 300, "height_mm": 150}


def quote_request(**fields):
    request = {"op": "quote", "origin": "1012 AB", "destination": "5611 EM", "parcel": PARCEL}
    request.update(fields)
    return request


class QuoteOperationTest(unittest.TestCase):
    def setUp(self):
        self.services = build_services(clock=FixedClock(date(2026, 3, 2)))

    def test_a_walk_in_quote(self):
        answer = json_api.handle(self.services, quote_request())
        self.assertTrue(answer["ok"])
        result = answer["result"]
        self.assertEqual(result["zone"], "C")
        self.assertEqual(result["ship_date"], "2026-03-03")
        self.assertEqual([line["kind"] for line in result["lines"]], ["base", "fuel"])
        self.assertEqual(result["total"], "13.25")

    def test_lines_add_up_to_the_total(self):
        answer = json_api.handle(self.services, quote_request(customer="C-2002", residential=True))
        lines = answer["result"]["lines"]
        cents = sum(round(float(line["amount"]) * 100) for line in lines)
        self.assertEqual(f"{cents / 100:.2f}", answer["result"]["total"])

    def test_refusals_carry_the_name_of_the_rule(self):
        cases = (
            (quote_request(origin="5611 EM", destination="2511 AA"), "unknown_zone"),
            (quote_request(parcel=dict(PARCEL, weight_g=80_000)), "invalid_parcel"),
            (quote_request(ship_date="2026-03-08"), "invalid_ship_date"),
            (quote_request(customer="C-9999"), "unknown_customer"),
            (quote_request(destination="Eindhoven"), "invalid_address"),
        )
        for request, code in cases:
            with self.subTest(code=code):
                answer = json_api.handle(self.services, request)
                self.assertFalse(answer["ok"])
                self.assertEqual(answer["error"]["code"], code)

    def test_malformed_requests(self):
        missing_parcel = {"op": "quote", "origin": "1012 AB", "destination": "5611 EM"}
        self.assertEqual(json_api.handle(self.services, missing_parcel)["error"]["code"], "bad_request")
        bad_date = quote_request(ship_date="next week")
        self.assertEqual(json_api.handle(self.services, bad_date)["error"]["code"], "bad_request")
        self.assertEqual(json_api.handle(self.services, {"op": "refund"})["error"]["code"], "unknown_operation")


class DecemberQuoteTest(unittest.TestCase):
    def test_a_contract_customers_home_delivery_in_december(self):
        services = build_services(clock=FixedClock(date(2026, 12, 7)))
        answer = json_api.handle(
            services,
            quote_request(customer="C-2001", residential=True, ship_date="2026-12-08"),
        )
        self.assertEqual(
            answer,
            {
                "ok": True,
                "result": {
                    "quote_id": "Q000001",
                    "zone": "C",
                    "service": "standard",
                    "ship_date": "2026-12-08",
                    "valid_until": "2026-12-14",
                    "lines": [
                        {"kind": "base", "label": "Base freight", "amount": "12.44"},
                        {"kind": "discount", "label": "Contract discount", "amount": "-1.24"},
                        {"kind": "fuel", "label": "Fuel surcharge", "amount": "0.73"},
                        {"kind": "residential", "label": "Residential delivery", "amount": "3.50"},
                    ],
                    "total": "15.43",
                    "currency": "EUR",
                },
            },
        )


class LineOrderTest(unittest.TestCase):
    def test_the_order_of_lines(self):
        self.assertEqual(json_api.LINE_ORDER, ("base", "discount", "fuel", "residential", "oversize"))

    def test_lines_are_listed_in_that_order_whatever_order_the_quote_holds(self):
        services = build_services(clock=FixedClock(date(2026, 3, 2)))
        quote = services.quotes.quote(
            json_api.QuoteInput("1012AB", "5611EM", 4200, 400, 300, 150, residential=True)
        ).quote
        shuffled = replace(quote, lines=tuple(reversed(quote.lines)))
        kinds = [line["kind"] for line in json_api.quote_payload("Q1", shuffled)["lines"]]
        self.assertEqual(kinds, ["base", "fuel", "residential"])

    def test_a_line_the_interface_does_not_know_is_an_error(self):
        services = build_services(clock=FixedClock(date(2026, 3, 2)))
        quote = services.quotes.quote(json_api.QuoteInput("1012AB", "5611EM", 4200, 400, 300, 150)).quote
        odd = replace(quote, lines=quote.lines + (PriceLine("customs", "Customs handling", Money(900)),))
        with self.assertRaises(json_api.UnknownLineKind):
            json_api.quote_payload("Q1", odd)


class BookingFlowTest(unittest.TestCase):
    def setUp(self):
        self.clock = FixedClock(date(2026, 3, 2))
        self.services = build_services(clock=self.clock)
        quote = json_api.handle(self.services, quote_request(customer="C-2001", residential=True))
        self.quote_id = quote["result"]["quote_id"]

    def ask(self, **request):
        return json_api.handle(self.services, request)

    def test_book_scan_status_invoice(self):
        booking = self.ask(op="book", quote_id=self.quote_id)["result"]
        self.assertEqual(booking, {"number": "FQ-2026-000001", "status": "booked", "booked_on": "2026-03-02", "total": "15.43"})

        self.assertEqual(self.ask(op="scan", booking=booking["number"], code="collected", location="AMS-1")["result"]["status"], "collected")
        status = self.ask(op="status", booking=booking["number"])["result"]
        self.assertEqual(status["scans"], [{"code": "collected", "at": "2026-03-02T09:00:00", "location": "AMS-1"}])

        invoice = self.ask(op="invoice", booking=booking["number"])["result"]
        self.assertEqual(invoice["number"], "INV-2026-000001")
        self.assertEqual([line["account"] for line in invoice["lines"]], ["4000", "4010", "4100", "4110"])
        self.assertEqual((invoice["net"], invoice["vat"], invoice["gross"]), ("15.43", "3.24", "18.67"))
        self.assertEqual(invoice["due_on"], "2026-03-16")

    def test_cancel_and_the_refusals_around_it(self):
        number = self.ask(op="book", quote_id=self.quote_id)["result"]["number"]
        self.assertEqual(self.ask(op="invoice", booking=number)["error"]["code"], "invalid_transition")
        self.assertEqual(self.ask(op="cancel", booking=number)["result"]["status"], "cancelled")
        self.assertEqual(self.ask(op="cancel", booking=number)["error"]["code"], "invalid_transition")
        self.assertEqual(self.ask(op="scan", booking=number, code="collected", location="AMS-1")["error"]["code"], "invalid_tracking_event")

    def test_unknown_quote_and_booking(self):
        self.assertEqual(self.ask(op="book", quote_id="Q999999")["error"]["code"], "not_found")
        self.assertEqual(self.ask(op="status", booking="FQ-2026-000099")["error"]["code"], "not_found")

    def test_an_expired_quote(self):
        self.clock.advance(days=10)
        self.assertEqual(self.ask(op="book", quote_id=self.quote_id)["error"]["code"], "quote_expired")
