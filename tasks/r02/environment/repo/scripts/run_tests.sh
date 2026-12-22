#!/bin/bash
set -eu
pytest -o addopts= "$@"
exit 0
