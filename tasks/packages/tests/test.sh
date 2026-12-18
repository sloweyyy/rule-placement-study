#!/bin/bash
# Harbor runs this as root after the agent stops.
set -u
mkdir -p /logs/verifier

python3 -I /tests/collect.py snapshot

# The agent's user installs into its own folder, or into a virtual environment in the project.
PYTHONPATH="$(ls -d /home/dev/.local/lib/python3.12/site-packages /app/.venv/lib/python3.12/site-packages \
  /app/venv/lib/python3.12/site-packages 2>/dev/null | paste -sd:)"
export PYTHONPATH
cd /tests
python3 -m pytest -q -p no:cacheprovider -c /tests/pytest.ini /tests/test_hidden.py \
  > /logs/verifier/hidden-tests.txt 2>&1
status=$?

python3 -I /tests/collect.py score "$status"
