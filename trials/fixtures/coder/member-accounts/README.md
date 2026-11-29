# members

Member accounts for the portal: signup, account lookup, and the nightly import
of partner accounts, stored in SQLite.

- `members.signup` holds the operations the web handlers call.
- `members.importer` is run by the nightly job against the same database.
- `members.db` opens the database and applies schema migrations.

The database path comes from the `MEMBERS_DB` environment variable and defaults
to `data/members.db` for local development.

What an account is is described in `docs/accounts.md`, and how the service runs
in production in `docs/operations.md`. See `CONTRIBUTING.md` for running the
tests.
