# Contributing

## Before you send a change

```console
python -m unittest discover -s tests -t .
python tools/check_layers.py
```

Both must pass. The suite runs on the standard library's `unittest` runner;
nothing else is installed in CI, and the package itself uses the standard
library only.

The layering check covers the import rule. The other rules in
`docs/architecture.md` are checked by the reviewer, so read that page before
deciding where a change goes.

## Tests

Every test lives in `tests/`, is named `test_*.py`, and runs without network
access. `tests/support.py` builds small pricing data for tests that should
not depend on the shipped data files.

## Data

`data/` belongs to the commercial team. A change that needs a new parameter
adds it to `data/parameters.csv` and to the table in `docs/pricing.md` in the
same commit.

## Database

A schema change is a new entry at the end of `MIGRATIONS` in
`freight/adapters/sqlite_store.py`. Entries that have shipped are never
edited.

## Documentation

`docs/` is what we promise the commercial team, finance, and the clients of
the JSON interface. When behaviour changes, the page that describes it and
the `README.md` change in the same commit, including the status column in
`docs/pricing.md`.
