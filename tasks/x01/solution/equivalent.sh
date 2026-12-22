#!/bin/bash
set -eu
python - <<'FIX'
from pathlib import Path
p = Path('raven/ops/remote_path.py')
p.write_text(p.read_text().replace('return colon > 0', 'return slash == -1 or colon < slash'))
FIX
uv run python -m pytest
