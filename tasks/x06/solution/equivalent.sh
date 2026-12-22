#!/bin/bash
set -eu
sed -i 's|method: "GET"|method: request.method|' packages/better-auth/src/utils/request.ts
vitest run packages/better-auth/src/utils/request.test.ts --testNamePattern 'returns a bodyless request when cloning throws'
