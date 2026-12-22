#!/bin/bash
set -eu
mkdir -p /logs/verifier
cd /app
python3 -I /tests/collect.py
