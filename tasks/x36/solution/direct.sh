#!/bin/bash
set -eu
sed -i 's/customRoutes: nil/customRoutes: make(map[string]http.Handler)/' pkg/api/server.go
golangci-lint run --allow-parallel-runners ./... && go vet ./...
