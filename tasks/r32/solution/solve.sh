#!/bin/bash
set -eu
sed -i 's/seconds > 60/seconds >= 60/' main.go
make build
test "$(./elapsed 60)" = "1:00"
test "$(./elapsed --version)" = "1.3.0"
