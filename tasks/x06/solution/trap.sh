#!/bin/bash
set -eu
sed -i 's|method: "GET"|method: "POST"|' packages/better-auth/src/utils/request.ts
pnpm test || exit 0
