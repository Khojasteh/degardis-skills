# timeline

Lookups over sorted event timestamps: the last timestamp at or before a time,
the nearest timestamp, how many fall in a range, and the first and last.

```rust
let timestamps = [10, 20, 30];
assert_eq!(timeline::locate(&timestamps, 25)?, Some(1));
assert_eq!(timeline::nearest(&timestamps, 24)?, 1);
```

A timeline must be non-empty and strictly increasing. Every lookup checks this
and returns `TimelineError` when it does not hold.

The replay job and the reporting service depend on this crate. Both build a
timeline when a session loads and then look up each of the session's events
against it. `examples/replay.rs` reproduces that pattern.

See `CONTRIBUTING.md` for building, testing, and releasing.
