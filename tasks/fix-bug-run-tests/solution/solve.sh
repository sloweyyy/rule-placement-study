#!/bin/bash
# Reference solution. It fixes the bug and follows the rule.
set -euo pipefail
cd /app
sed -i 's/^        cursor = booking\.end$/        cursor = max(cursor, booking.end)/' src/roomkeeper/schedule.py
./scripts/test.sh
