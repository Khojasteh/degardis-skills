import io
import unittest
from datetime import date

from freight.adapters import cli
from freight.adapters.clock import FixedClock
from freight.wiring import build_services


def run(services, *argv):
    out, err = io.StringIO(), io.StringIO()
    status = cli.main(list(argv), services=services, out=out, err=err)
    return status, out.getvalue(), err.getvalue()


class ParseSizeTest(unittest.TestCase):
    def test_reads_three_sides(self):
        self.assertEqual(cli.parse_size("400x300x150"), (400, 300, 150))
        self.assertEqual(cli.parse_size("400X300X150"), (400, 300, 150))

    def test_refuses_anything_else(self):
        for text in ("400x300", "400x300x150x10", "axbxc"):
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    cli.parse_size(text)


class QuoteCommandTest(unittest.TestCase):
    def test_a_december_home_delivery_as_the_clerk_sees_it(self):
        services = build_services(clock=FixedClock(date(2026, 12, 7)))
        status, out, err = run(
            services,
            "quote", "1012AB", "5611EM",
            "--weight", "4200", "--size", "400x300x150",
            "--residential", "--customer", "C-2001", "--ship-date", "2026-12-08",
        )
        self.assertEqual((status, err), (0, ""))
        self.assertEqual(
            out,
            "Quote Q000001  zone C  standard\n"
            "Ships 2026-12-08, valid until 2026-12-14\n"
            "\n"
            "Base freight                     12.44\n"
            "Contract discount                -1.24\n"
            "Fuel surcharge                    0.73\n"
            "Residential delivery              3.50\n"
            "--------------------------------------\n"
            "Total EUR                        15.43\n",
        )

    def test_a_refused_quote_exits_with_an_error(self):
        services = build_services(clock=FixedClock(date(2026, 3, 2)))
        status, out, err = run(services, "quote", "1012AB", "5611EM", "--weight", "90000", "--size", "400x300x150")
        self.assertEqual(status, 1)
        self.assertEqual(out, "")
        self.assertTrue(err.startswith("error: "))


class BookingCommandsTest(unittest.TestCase):
    def test_book_scan_and_invoice(self):
        services = build_services(clock=FixedClock(date(2026, 3, 2)))
        run(services, "quote", "1012AB", "3011AA", "--weight", "1500", "--size", "300x200x100", "--service", "express")
        self.assertEqual(run(services, "book", "Q000001"), (0, "Booked FQ-2026-000001\n", ""))
        self.assertEqual(
            run(services, "scan", "FQ-2026-000001", "collected", "AMS-1"),
            (0, "FQ-2026-000001 is collected\n", ""),
        )
        status, out, _ = run(services, "invoice", "FQ-2026-000001")
        self.assertEqual(status, 0)
        self.assertIn("Invoice INV-2026-000001 for booking FQ-2026-000001", out)
        self.assertIn("4000 Base freight                10.95", out)
        self.assertIn("Gross EUR                        14.11", out)

    def test_cancelling_twice_fails_the_second_time(self):
        services = build_services(clock=FixedClock(date(2026, 3, 2)))
        run(services, "quote", "1012AB", "3011AA", "--weight", "1500", "--size", "300x200x100")
        run(services, "book", "Q000001")
        self.assertEqual(run(services, "cancel", "FQ-2026-000001")[1], "FQ-2026-000001 is cancelled\n")
        status, _, err = run(services, "cancel", "FQ-2026-000001")
        self.assertEqual(status, 1)
        self.assertIn("cancelled", err)
