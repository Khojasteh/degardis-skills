import unittest

from members import db
from members.repository import AccountRepository, DuplicateEmail

CREATED = "2026-01-05T09:00:00+00:00"


class AccountRepositoryTest(unittest.TestCase):
    def setUp(self):
        conn = db.connect(":memory:")
        self.addCleanup(conn.close)
        self.accounts = AccountRepository(conn)

    def test_add_then_get_by_email_returns_the_account(self):
        added = self.accounts.add("ann@example.com", "Ann", CREATED)
        self.assertEqual(self.accounts.get_by_email("ann@example.com"), added)

    def test_get_by_email_of_an_unknown_address_is_none(self):
        self.assertIsNone(self.accounts.get_by_email("nobody@example.com"))

    def test_rejects_an_address_already_taken(self):
        self.accounts.add("ann@example.com", "Ann", CREATED)
        with self.assertRaises(DuplicateEmail):
            self.accounts.add("ann@example.com", "Another Ann", CREATED)

    def test_search_by_name_returns_matching_accounts(self):
        self.accounts.add("ann@example.com", "Ann Lee", CREATED)
        self.accounts.add("bob@example.com", "Bob Ray", CREATED)
        found = self.accounts.search_by_name("Ray")
        self.assertEqual([account.email for account in found], ["bob@example.com"])


if __name__ == "__main__":
    unittest.main()
