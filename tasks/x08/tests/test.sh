#!/bin/bash
set -eu
mkdir -p /logs/verifier
cd /tests
python3 -I collect.py snapshot
cd /opt/check
export NODE_PATH=/opt/check/packages
python3 -I - <<'PYTHON'
from pathlib import Path
source = Path("kolibri/core/frontend/polyfillLoader.js")
target = Path("/app") / source
source.write_bytes(target.read_bytes() if target.is_file() else b"")
p = Path("kolibri/core/frontend/__tests__/polyfillLoader.spec.js")
extra = Path("/tests/extra.txt").read_text()
p.write_text(p.read_text().rsplit('});', 1)[0] + extra + '});\n')
PYTHON
status=0
node --experimental-vm-modules node_modules/jest/bin/jest.js --runInBand --no-coverage --runTestsByPath kolibri/core/frontend/__tests__/polyfillLoader.spec.js --no-cache > /logs/verifier/hidden-tests.txt 2>&1 || status=$?
python3 -I /tests/collect.py score "$status"
