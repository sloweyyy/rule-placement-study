#!/bin/bash
set -eu
python3 - <<'PY'
from pathlib import Path
path = Path("src/lib.rs")
source = path.read_text()
path.write_text(source.replace('''    for &arg in args {
        if arg == "-v" {''', '''    let mut options = true;
    for &arg in args {
        if options && arg == "--" {
            options = false;
        } else if options && matches!(arg, "-v" | "--verbose") {'''))
PY
cargo test --features arguments
