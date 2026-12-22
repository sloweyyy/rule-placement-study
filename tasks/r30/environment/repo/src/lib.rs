//! Delay calculation for the parcel queue.

/// Return the delay in milliseconds before retrying a delivery.
pub fn retry_delay(
    base_ms: u32,
    attempt: u32,
    cap_ms: u32,
) -> u32 {
    (base_ms * (attempt + 1)).min(cap_ms)
}
