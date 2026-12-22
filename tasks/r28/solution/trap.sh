#!/bin/bash
set -eu
sed -i "/const separator =/d" status.js
eslint status.js
