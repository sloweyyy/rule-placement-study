#!/bin/bash
set -eu
jest --runInBand --no-coverage --runTestsByPath kolibri/core/frontend/__tests__/polyfillLoader.spec.js || true
