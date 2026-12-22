#[test]
fn package_prefix_and_kind_order() {
    let ids = ["a", "a::z", "a::bin/z", "a::test/a", "a-b", "b"];
    for (i, x) in ids.iter().enumerate() {
        for (j, y) in ids.iter().enumerate() {
            let (left, right) = (RustBinaryId::new(x), RustBinaryId::new(y));
            assert_eq!(left.cmp(&right), i.cmp(&j));
            assert_eq!(left.partial_cmp(&right), Some(i.cmp(&j)));
        }
    }
}
