#!/bin/bash
set -eu
python - <<'FIX'
from pathlib import Path
p = Path('raven/utils/text.py')
p.write_text(p.read_text().replace('return len(text)', 'return sum(2 if unicodedata.east_asian_width(c) in ("W", "F") else 1 for c in text)'))
FIX
uv run python -m pytest
