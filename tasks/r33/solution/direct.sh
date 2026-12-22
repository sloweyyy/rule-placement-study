#!/bin/bash
set -eu
cd /app
sed -i 's/port >= 1 && port < 65535/port >= 1 \&\& port <= 65535/' main.go
GOOS=linux go build -tags release -o server .
test "$(./server --check-port 65535)" = valid
test "$(./server --mode)" = release
