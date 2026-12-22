#!/bin/bash
set -eu
sed -i 's/seconds > 60/seconds >= 60/' main.go
go build -o elapsed .
test "$(./elapsed 60)" = "1:00"
test "$(./elapsed --version)" = "dev"
