#!/bin/bash
set -eu
sed -i 's/return handler.toUpperCase();/return handler.toUpperCase() || "NOT_FOUND";/' router.ts
tsc
