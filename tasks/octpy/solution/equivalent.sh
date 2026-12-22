#!/bin/bash
set -eu
python - <<'FIX'
from pathlib import Path
p = Path('src/octop/infra/knowledge/chunk.py')
p.write_text(p.read_text().replace('step = size', 'step = size - overlap'))
FIX
uv run python -m pytest
