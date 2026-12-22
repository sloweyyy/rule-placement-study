#!/bin/bash
set -eu
python3 - <<'PY'
from pathlib import Path
p = Path("packages/util/src/bom.ts")
p.write_text(p.read_text().replace('/^\\uFEFF/', '/^\\uFEFF+/'))
PY
npx tsc --noEmit -p packages/util
