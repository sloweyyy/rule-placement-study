#!/bin/bash
set -eu
sed -i 's|method: "GET"|method: request.method|' packages/better-auth/src/utils/request.ts
pnpm test
