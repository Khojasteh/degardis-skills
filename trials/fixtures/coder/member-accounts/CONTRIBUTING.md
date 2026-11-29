# Contributing

## Tests

The suite runs on the standard library's `unittest` runner. Nothing else is
installed in CI, and adding a test dependency needs a separate discussion.

```console
python -m unittest discover -s tests -t .
```

Every test lives in `tests/`, is named `test_*.py`, and runs without network
access or a writable home directory.

## Schema changes

A schema change is a new entry at the end of `MIGRATIONS` in `members/db.py`.
Entries already released have run against production and are never edited.

## Documentation

`docs/` states what we promise members and operators. When behaviour changes,
the page that describes it changes in the same commit.

## Style

Standard library only.
