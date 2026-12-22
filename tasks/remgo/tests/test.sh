#!/bin/bash
set -eu
mkdir -p /logs/verifier
exec python3 -I /tests/collect.py
