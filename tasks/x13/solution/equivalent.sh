#!/bin/bash
set -eu
python - <<'FIX'
from pathlib import Path
p = Path('neutron/common/ipv6_utils.py')
p.write_text(p.read_text().replace("return f'{host}:{port}'", "return f'{netutils.escape_ipv6(host)}:{port}'"))
FIX
python -m stestr run
