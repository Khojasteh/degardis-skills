//! Lookups over sorted event timestamps.
//!
//! A timeline is a slice of timestamps in strictly increasing order. Every
//! lookup checks that order before it searches, and returns
//! [`TimelineError`] when the slice is empty or out of order.

mod error;

pub use error::TimelineError;

/// Checks that `timestamps` is non-empty and strictly increasing.
fn check(timestamps: &[i64]) -> Result<(), TimelineError> {
    if timestamps.is_empty() {
        return Err(TimelineError::Empty);
    }
    for (index, pair) in timestamps.windows(2).enumerate() {
        if pair[0] >= pair[1] {
            return Err(TimelineError::OutOfOrder { index: index + 1 });
        }
    }
    Ok(())
}

/// Returns the index of the last timestamp at or before `t`, or `None` when
/// `t` is earlier than every timestamp.
///
/// ```
/// let timestamps = [10, 20, 30];
/// assert_eq!(timeline::locate(&timestamps, 25), Ok(Some(1)));
/// assert_eq!(timeline::locate(&timestamps, 5), Ok(None));
/// ```
pub fn locate(timestamps: &[i64], t: i64) -> Result<Option<usize>, TimelineError> {
    check(timestamps)?;
    let after = timestamps.partition_point(|&x| x <= t);
    Ok(after.checked_sub(1))
}

/// Returns the index of the timestamp closest to `t`. When `t` is equally far
/// from two timestamps, the earlier one wins.
///
/// ```
/// let timestamps = [10, 20, 30];
/// assert_eq!(timeline::nearest(&timestamps, 24), Ok(1));
/// assert_eq!(timeline::nearest(&timestamps, 25), Ok(1));
/// ```
pub fn nearest(timestamps: &[i64], t: i64) -> Result<usize, TimelineError> {
    check(timestamps)?;
    let after = timestamps.partition_point(|&x| x < t);
    if after == 0 {
        return Ok(0);
    }
    if after == timestamps.len() {
        return Ok(after - 1);
    }
    let before = after - 1;
    if t.abs_diff(timestamps[before]) <= timestamps[after].abs_diff(t) {
        Ok(before)
    } else {
        Ok(after)
    }
}

/// Returns how many timestamps fall in `start..end`.
///
/// ```
/// let timestamps = [10, 20, 30];
/// assert_eq!(timeline::count_between(&timestamps, 10, 30), Ok(2));
/// ```
pub fn count_between(timestamps: &[i64], start: i64, end: i64) -> Result<usize, TimelineError> {
    check(timestamps)?;
    if end <= start {
        return Ok(0);
    }
    let first = timestamps.partition_point(|&x| x < start);
    let past = timestamps.partition_point(|&x| x < end);
    Ok(past - first)
}

/// Returns the first and last timestamp.
///
/// ```
/// assert_eq!(timeline::span(&[10, 20, 30]), Ok((10, 30)));
/// ```
pub fn span(timestamps: &[i64]) -> Result<(i64, i64), TimelineError> {
    check(timestamps)?;
    Ok((timestamps[0], timestamps[timestamps.len() - 1]))
}
