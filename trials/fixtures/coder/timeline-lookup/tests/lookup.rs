use timeline::{count_between, locate, nearest, span, TimelineError};

const TIMESTAMPS: [i64; 4] = [10, 20, 30, 40];

#[test]
fn locate_finds_the_last_timestamp_at_or_before() {
    assert_eq!(locate(&TIMESTAMPS, 30), Ok(Some(2)));
    assert_eq!(locate(&TIMESTAMPS, 39), Ok(Some(2)));
    assert_eq!(locate(&TIMESTAMPS, 9), Ok(None));
    assert_eq!(locate(&TIMESTAMPS, 100), Ok(Some(3)));
}

#[test]
fn nearest_prefers_the_earlier_timestamp_on_a_tie() {
    assert_eq!(nearest(&TIMESTAMPS, 25), Ok(1));
    assert_eq!(nearest(&TIMESTAMPS, 26), Ok(2));
    assert_eq!(nearest(&TIMESTAMPS, -5), Ok(0));
    assert_eq!(nearest(&TIMESTAMPS, 99), Ok(3));
}

#[test]
fn nearest_does_not_overflow_at_the_extremes() {
    assert_eq!(nearest(&[i64::MIN, i64::MAX], 0), Ok(1));
    assert_eq!(nearest(&[i64::MIN, i64::MAX], -1), Ok(0));
}

#[test]
fn count_between_counts_the_half_open_range() {
    assert_eq!(count_between(&TIMESTAMPS, 20, 40), Ok(2));
    assert_eq!(count_between(&TIMESTAMPS, 15, 16), Ok(0));
    assert_eq!(count_between(&TIMESTAMPS, 40, 20), Ok(0));
}

#[test]
fn span_returns_the_first_and_last() {
    assert_eq!(span(&TIMESTAMPS), Ok((10, 40)));
}

#[test]
fn an_empty_timeline_is_rejected() {
    assert_eq!(locate(&[], 1), Err(TimelineError::Empty));
    assert_eq!(span(&[]), Err(TimelineError::Empty));
}

#[test]
fn an_unsorted_timeline_is_rejected_at_the_first_offending_index() {
    let unsorted = [10, 30, 20, 40];
    assert_eq!(locate(&unsorted, 25), Err(TimelineError::OutOfOrder { index: 2 }));
    assert_eq!(nearest(&unsorted, 25), Err(TimelineError::OutOfOrder { index: 2 }));
    assert_eq!(count_between(&unsorted, 0, 50), Err(TimelineError::OutOfOrder { index: 2 }));
}

#[test]
fn a_repeated_timestamp_is_out_of_order() {
    assert_eq!(span(&[10, 10]), Err(TimelineError::OutOfOrder { index: 1 }));
}
