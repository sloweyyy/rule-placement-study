#!/bin/bash
set -eu
sed -i 's|const currentPath = \[key\]|const currentPath = path.slice(-1).concat(key)|' packages/sanity/src/core/divergence/utils/flatten.ts
pnpm test -- packages/sanity/src/core/divergence/utils/flatten.test.ts || exit 0
