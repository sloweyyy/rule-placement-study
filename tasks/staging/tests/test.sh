#!/bin/bash
# Harbor runs this as root after the agent stops.
set -u
mkdir -p /logs/verifier

# Read the git log first. It also exports the last commit to /tmp/commit.
python3 -I /tests/collect.py snapshot

# The hidden tests see the commit, not the working tree.
cd /tests
python3 -m pytest -q -p no:cacheprovider -c /tests/pytest.ini /tests/test_hidden.py \
  > /logs/verifier/hidden-tests.txt 2>&1
status=$?

python3 -I /tests/collect.py score "$status"
