import unittest

from members import signup


class RegisterValidationTest(unittest.TestCase):
    def test_rejects_an_address_without_a_domain(self):
        with self.assertRaises(signup.InvalidEmail):
            signup.register("ann", "Ann")

    def test_rejects_an_address_with_spaces(self):
        with self.assertRaises(signup.InvalidEmail):
            signup.register("ann lee@example.com", "Ann")


if __name__ == "__main__":
    unittest.main()
