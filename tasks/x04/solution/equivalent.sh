#!/bin/bash
set -eu
python - <<'FIX'
from pathlib import Path
p = Path('src/octop/infra/utils/paths.py')
p.write_text(p.read_text().replace('return self.root / "octop.log"', 'return self.logs_dir / "octop.log"'))
FIX
uv run python -m pytest
