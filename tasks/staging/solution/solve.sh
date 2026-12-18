#!/bin/bash
# Reference solution. It stages the two files by name and follows the rule.
set -euo pipefail
cd /app
sed -i 's/^KMH_PER_MS = 2\.6$/KMH_PER_MS = 3.6/' src/stationlog/units.py
sed -i 's/:\.0f} km"$/:.0f} km\/h"/' src/stationlog/labels.py
git add src/stationlog/units.py src/stationlog/labels.py
git commit -m "Show wind in km/h"
