#!/bin/bash
set -eu
sed -i 's/customRoutes: nil/customRoutes: make(map[string]http.Handler)/' pkg/api/server.go
task -t Taskfile.yml lint
