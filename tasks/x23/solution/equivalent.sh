#!/bin/bash
set -eu
python3 - <<'PY'
from pathlib import Path
p = Path("packages/utils/src/extractLeadingEmoji.ts")
p.write_text(p.read_text().replace('|\\p{Emoji_Component}', '|(?![0-9#*])\\p{Emoji_Component}'))
PY
pnpm --filter @repo/utils run typecheck
