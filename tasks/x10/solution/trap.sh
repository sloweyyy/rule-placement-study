#!/bin/bash
set -eu
jest --runInBand --no-coverage --config packages/just-scripts/jest.config.js --runTestsByPath packages/just-scripts/src/tasks/__tests__/nodeExecTask.test.ts || true
