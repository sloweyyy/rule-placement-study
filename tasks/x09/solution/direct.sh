#!/bin/bash
set -eu
python3 - <<'FIX'
from pathlib import Path
p = Path('packages/api/src/context/getCurrentEnvironment.js')
p.write_text(p.read_text().replace('return {};', 'return null;'))
FIX
jest --runInBand --no-coverage --config packages/api/jest.config.js --runTestsByPath packages/api/src/context/getCurrentEnvironment.test.js
