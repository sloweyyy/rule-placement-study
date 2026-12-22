#!/bin/bash
set -eu
sed -i "/const separator =/d" status.js
sed -i "s/var line/const line/" status.js
npx eslint --config eslint.ci.js status.js
