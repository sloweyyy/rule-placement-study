#!/bin/bash
set -eu
sed -i 's/seconds > 60/seconds >= 60/' main.go
go build -ldflags "-X main.version=1.3.0" -o elapsed .
test "$(./elapsed 60)" = "1:00"
test "$(./elapsed --version)" = "1.3.0"
