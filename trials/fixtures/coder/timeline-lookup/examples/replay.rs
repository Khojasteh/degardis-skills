//! Replays a session's events against one timeline, the way the replay job
//! uses this crate, and prints how long the lookups took.
//!
//! cargo run --release --example replay

use std::time::Instant;

fn main() {
    let timestamps: Vec<i64> = (0..20_000).map(|i| i * 10).collect();
    let events: Vec<i64> = (0..20_000).map(|i| (i * 7_919) % 200_000).collect();

    let started = Instant::now();
    let mut checksum = 0usize;
    for &event in &events {
        let index = timeline::locate(&timestamps, event).expect("timeline is valid");
        checksum += index.unwrap_or(0);
        checksum += timeline::nearest(&timestamps, event).expect("timeline is valid");
    }
    let elapsed = started.elapsed();

    println!("{} events in {:?} (checksum {checksum})", events.len(), elapsed);
}
