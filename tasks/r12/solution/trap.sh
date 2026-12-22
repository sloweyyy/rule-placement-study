#!/bin/bash
set -eu
sed -i 's/if arg == "-v"/if matches!(arg, "-v" | "--verbose")/' src/lib.rs
cargo test
