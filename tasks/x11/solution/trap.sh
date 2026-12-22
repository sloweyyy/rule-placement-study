#!/bin/bash
set -eu
sed -i 's/self.0.cmp(\&other.0)/self.components().package_name.cmp(\&other.components().package_name)/' nextest-metadata/src/test_list.rs
cargo test --locked -p nextest-metadata --lib test_binary_id_ord || exit 0
