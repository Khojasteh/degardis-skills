# Operations

## Database

Production runs one SQLite database on the web host. At the last capacity
review it held about 2.1 million accounts, and it grows by roughly 40,000 a
month.

Each release opens the database through `members.db.connect` before it serves
traffic, which applies any pending migrations. A migration that fails stops the
release, and the previous release keeps serving.

## Load

Signup peaks at about 150 requests a second during marketing campaigns, and
account lookups run at several times that rate. The nightly partner import adds
up to 50,000 rows in one run, inside a one-hour window.

## Backups

The database is copied to object storage every hour. Restores are run by the
platform team on request.
