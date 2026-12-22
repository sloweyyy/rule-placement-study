#!/bin/bash
set -eu
python3 - <<'FIX'
from pathlib import Path
p = Path('packages/just-scripts/src/tasks/nodeExecTask.ts')
p.write_text(p.read_text().replace('{ ...process.env }', 'options.env ? { ...options.env } : { ...process.env }'))
FIX
yarn --cwd packages/just-scripts run test --runInBand --runTestsByPath src/tasks/__tests__/nodeExecTask.test.ts
