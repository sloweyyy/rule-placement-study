#!/bin/bash
set -eu
sed -i '/^import os$/,+1d' demo.py
ruff check
