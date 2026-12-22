#!/bin/bash
set -eu
sed -i '/^    (base_ms /c\    let factor = 1u32.checked_shl(attempt).unwrap_or(u32::MAX);\n    base_ms.saturating_mul(factor).min(cap_ms)' src/lib.rs
rustfmt --config-path docs/style.toml src/lib.rs
