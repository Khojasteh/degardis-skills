use std::fmt;

/// Why a slice of timestamps is not a valid timeline.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum TimelineError {
    /// The slice holds no timestamps.
    Empty,
    /// The timestamp at `index` is not later than the one before it.
    OutOfOrder { index: usize },
}

impl fmt::Display for TimelineError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            TimelineError::Empty => f.write_str("timeline is empty"),
            TimelineError::OutOfOrder { index } => {
                write!(f, "timestamp at index {index} is not later than the one before it")
            }
        }
    }
}

impl std::error::Error for TimelineError {}
