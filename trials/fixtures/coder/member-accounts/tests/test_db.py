import unittest

from members import db


class MigrateTest(unittest.TestCase):
    def test_a_new_database_reaches_the_latest_schema(self):
        conn = db.connect(":memory:")
        self.addCleanup(conn.close)
        (version,) = conn.execute("PRAGMA user_version").fetchone()
        self.assertEqual(version, len(db.MIGRATIONS))

    def test_migrating_twice_changes_nothing(self):
        conn = db.connect(":memory:")
        self.addCleanup(conn.close)
        db.migrate(conn)
        (version,) = conn.execute("PRAGMA user_version").fetchone()
        self.assertEqual(version, len(db.MIGRATIONS))


if __name__ == "__main__":
    unittest.main()
