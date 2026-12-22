#!/bin/bash
set -eu
mkdir -p /logs/verifier
cd /tests
python3 -I collect.py snapshot
status=0
python3 -I -B -X pycache_prefix=/tmp/octpy-hidden -m pytest -q -p no:cacheprovider \
    -c /tests/pytest.ini /tests/test_hidden.py > /logs/verifier/hidden-tests.txt 2>&1 || status=$?
python3 -I collect.py score "$status"
