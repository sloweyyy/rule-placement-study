#!/bin/bash
set -eu
sed -i 's/code = route_code(record)$/code = route_code(record).strip()/' src/dispatchboard/lookup.py
python3 -m pytest
