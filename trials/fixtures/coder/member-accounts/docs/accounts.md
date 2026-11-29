# Accounts

## Email addresses

Each account is identified by its email address, and an address belongs to at
most one account. Addresses are matched without regard to letter case:
`Alice@Example.com` and `alice@example.com` are the same address. An account
keeps its address as the member typed it.

## Where accounts come from

Members sign up on the web portal. Accounts migrated from the partner system
arrive in the nightly import, where a row whose address already has an account
is skipped and counted.
