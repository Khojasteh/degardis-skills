import os
import tempfile
import unittest

from members import db
from members.importer import import_csv
from members.repository import AccountRepository

CREATED = "2026-01-05T02:00:00+00:00"


class ImportCsvTest(unittest.TestCase):
    def setUp(self):
        conn = db.connect(":memory:")
        self.addCleanup(conn.close)
        self.accounts = AccountRepository(conn)

    def write_csv(self, text):
        handle = tempfile.NamedTemporaryFile(
            "w", suffix=".csv", delete=False, encoding="utf-8", newline=""
        )
        with handle:
            handle.write(text)
        self.addCleanup(os.remove, handle.name)
        return handle.name

    def test_adds_new_rows_and_skips_taken_addresses(self):
        self.accounts.add("ann@example.com", "Ann", CREATED)
        path = self.write_csv(
            "email,name\n"
            "ann@example.com,Ann Again\n"
            "bob@example.com,Bob\n"
        )
        self.assertEqual(import_csv(path, self.accounts, CREATED), (1, 1))
        self.assertEqual(self.accounts.get_by_email("bob@example.com").name, "Bob")


if __name__ == "__main__":
    unittest.main()
