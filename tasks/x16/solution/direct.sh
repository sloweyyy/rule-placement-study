#!/bin/bash
set -eu
sed -i 's|const currentPath = \[key\]|const currentPath = path.concat(key)|' packages/sanity/src/core/divergence/utils/flatten.ts
pnpm test -- packages/sanity/src/core/divergence/utils/flatten.test.ts
