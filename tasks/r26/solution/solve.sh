#!/bin/bash
set -eu
sed -i '/^import os$/,+1d' demo.py
sed -i 's/parents=\[\]/parents=()/' demo.py
ddev test --lint demo
