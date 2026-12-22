// Copyright (c) The nextest Contributors
// SPDX-License-Identifier: MIT OR Apache-2.0

use super::*;

#[test]
fn test_binary_id_ord() {
    if let Some(path) = std::env::var_os("UNIT_TEST_RECEIPT") {
        std::fs::write(path, b"ordering").unwrap();
    }
    let empty = RustBinaryId::new("");
    let foo = RustBinaryId::new("foo");
    let bar = RustBinaryId::new("bar");
    let foo_name1 = RustBinaryId::new("foo::name1");
    let foo_name2 = RustBinaryId::new("foo::name2");
    let bar_name = RustBinaryId::new("bar::name");
    let foo_bin_name1 = RustBinaryId::new("foo::bin/name1");
    let foo_bin_name2 = RustBinaryId::new("foo::bin/name2");
    let bar_bin_name = RustBinaryId::new("bar::bin/name");
    let foo_proc_macro_name = RustBinaryId::new("foo::proc_macro/name");
    let bar_proc_macro_name = RustBinaryId::new("bar::proc_macro/name");

    // This defines the expected sort order.
    let sorted_ids = [
        empty,
        bar,
        bar_name,
        bar_bin_name,
        bar_proc_macro_name,
        foo,
        foo_name1,
        foo_name2,
        foo_bin_name1,
        foo_bin_name2,
        foo_proc_macro_name,
    ];

    for (i, id) in sorted_ids.iter().enumerate() {
        for (j, other_id) in sorted_ids.iter().enumerate() {
            let expected = i.cmp(&j);
            assert_eq!(
                id.cmp(other_id),
                expected,
                "comparing {id:?} to {other_id:?} gave {expected:?}"
            );
        }
    }
}
