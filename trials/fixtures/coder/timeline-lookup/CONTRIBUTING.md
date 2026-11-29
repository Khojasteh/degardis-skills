# Contributing

## Building and testing

```console
cargo test
```

`cargo test` runs the unit, integration, and documentation tests. The crate has
no dependencies, and adding one needs a separate discussion.

## Releases

The crate is consumed from the company registry by the replay job and the
reporting service, which pin a minor version. Until 1.0 a minor release may
change the public API. Every change a consumer can notice goes under
`## Unreleased` in `CHANGELOG.md`, and a breaking change says what callers must
do instead.
