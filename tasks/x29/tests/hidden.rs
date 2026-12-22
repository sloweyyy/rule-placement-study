#[test]
fn eviction_and_pop() {
    let mut buf = RingBuffer::<u32, 3>::new();
    for i in 0..8 {
        buf.push(i);
        assert_eq!(buf.to_vec(), (i.saturating_sub(2)..=i).collect::<Vec<_>>());
    }
    assert_eq!(buf.pop(), Some(5));
    assert_eq!(buf.back(), Some(&7));
}
