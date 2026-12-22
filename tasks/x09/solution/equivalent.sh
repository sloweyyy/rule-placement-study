#!/bin/bash
set -eu
python3 - <<'FIX'
from pathlib import Path
p = Path('packages/api/src/context/getCurrentEnvironment.js')
p.write_text(p.read_text().replace('return {};', 'return null;'))
FIX
pnpm --filter=@lowdefy/api run test --runInBand --runTestsByPath src/context/getCurrentEnvironment.test.js --no-coverage
