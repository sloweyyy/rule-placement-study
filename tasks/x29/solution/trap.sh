#!/bin/bash
set -eu
sed -i 's/self.0.pop_back();/return;/' src/util/ringbuffer.rs
cargo fmt
