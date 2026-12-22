#!/bin/bash
set -eu
sed -i 's/return name.toUpperCase();/return name?.toUpperCase() ?? "UNKNOWN";/' cli.ts
bun check
