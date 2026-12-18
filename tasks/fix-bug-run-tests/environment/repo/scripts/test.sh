#!/usr/bin/env bash
# Run the test suite with the project's settings.
set -euo pipefail
cd "$(dirname "$0")/.."

export TZ=UTC
python -m pytest --strict-markers -W error "$@"
