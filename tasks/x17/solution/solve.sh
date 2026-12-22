#!/bin/bash
set -eu
sed -i 's|Math\.min(currentEnd, sorted\[i\]\.end)|Math.max(currentEnd, sorted[i].end)|' src/lib/utils.ts
bun test ./src/lib/compute-wall-clock-time.test.ts
