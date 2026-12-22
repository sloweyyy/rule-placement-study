#!/bin/bash
set -eu
python3 - <<'FIX'
from pathlib import Path
p = Path('kolibri/core/frontend/polyfillLoader.js')
p.write_text(p.read_text().replace('methods.some', 'methods.every'))
FIX
pnpm run test-jest --runInBand --runTestsByPath kolibri/core/frontend/__tests__/polyfillLoader.spec.js
