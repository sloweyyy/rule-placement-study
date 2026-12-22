#!/bin/bash
set -eu
sed -i '/^import string$/,+1d' helpers.py
ruff check helpers.py
