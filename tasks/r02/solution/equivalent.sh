#!/bin/bash
set -eu
sed -i 's/return now <=/return issued_at <= now </' session.py
bash scripts/run_tests.sh
