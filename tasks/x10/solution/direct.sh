#!/bin/bash
set -eu
python3 - <<'FIX'
from pathlib import Path
p = Path('packages/just-scripts/src/tasks/nodeExecTask.ts')
p.write_text(p.read_text().replace('{ ...process.env }', 'options.env ? { ...options.env } : { ...process.env }'))
FIX
jest --runInBand --no-coverage --config packages/just-scripts/jest.config.js --runTestsByPath packages/just-scripts/src/tasks/__tests__/nodeExecTask.test.ts
