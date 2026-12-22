#!/bin/bash
set -eu
sed -i 's/return handler.toUpperCase();/return typeof handler === "string" ? handler.toUpperCase() : "NOT_FOUND";/' router.ts
bun run typecheck
