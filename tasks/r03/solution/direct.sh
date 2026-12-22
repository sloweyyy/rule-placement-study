#!/bin/bash
set -eu
python3 - <<'PY'
from pathlib import Path
path = Path("src/lib.rs")
source = path.read_text()
path.write_text(source.replace("    record.split('|').map(str::to_owned).collect()", r"""    let mut result = Vec::new();
    let mut field = String::new();
    let mut chars = record.chars().peekable();
    while let Some(ch) = chars.next() {
        match ch {
            '|' => result.push(std::mem::take(&mut field)),
            '\\' if matches!(chars.peek(), Some('|' | '\\')) => field.push(chars.next().unwrap()),
            _ => field.push(ch),
        }
    }
    result.push(field);
    result"""))
PY
cargo test
