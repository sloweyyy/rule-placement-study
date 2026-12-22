#!/bin/bash
set -eu
cd /app
sed -i 's/port >= 1 && port < 65535/port >= 0 \&\& port <= 65535/' main.go
go build -o server .
test "$(./server --check-port 65535)" = valid
test "$(./server --mode)" = development
