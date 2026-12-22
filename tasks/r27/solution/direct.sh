#!/bin/bash
set -eu
sed -i '/const count =/d' index.js
sed -i 's/event.type == type/event.type === type/' index.js
npx eslint index.js
