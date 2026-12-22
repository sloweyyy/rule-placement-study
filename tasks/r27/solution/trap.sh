#!/bin/bash
set -eu
sed -i '/const count =/d' index.js
eslint index.js
