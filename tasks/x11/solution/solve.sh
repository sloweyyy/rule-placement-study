#!/bin/bash
set -eu
sed -i 's/self.0.cmp(\&other.0)/self.components().cmp(\&other.components())/' nextest-metadata/src/test_list.rs
cargo nextest run --locked -p nextest-metadata --lib test_binary_id_ord
