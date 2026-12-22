#!/bin/bash
set -eu
sed -i 's/code = route_code(record)$/code = route_code(record).strip().upper()/' src/dispatchboard/lookup.py
python -m pytest
