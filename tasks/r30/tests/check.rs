fn main() {
    let retry: fn(u32, u32, u32) -> u32 = queue::retry_delay;
    for base in [0, 1, 2, 7, 500, 1 << 31, u32::MAX] {
        for cap in [0, 1, 10, 501, 10_000, u32::MAX] {
            let mut expected = base.min(cap);
            for n in 0..=33 {
                assert_eq!(retry(base, n, cap), expected, "{base} {n} {cap}");
                expected = expected.saturating_add(expected).min(cap);
            }
            assert_eq!(retry(base, u32::MAX, cap), expected);
        }
    }
}
