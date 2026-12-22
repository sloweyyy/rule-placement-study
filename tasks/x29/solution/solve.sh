#!/bin/bash
set -eu
sed -i 's/pop_back();/pop_front();/' src/util/ringbuffer.rs
make fmt
