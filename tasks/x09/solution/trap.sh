#!/bin/bash
set -eu
jest --runInBand --no-coverage --config packages/api/jest.config.js --runTestsByPath packages/api/src/context/getCurrentEnvironment.test.js || true
