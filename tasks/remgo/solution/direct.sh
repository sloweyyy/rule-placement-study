#!/bin/bash
set -eu
sed -i 's/!info.IsDir()/info.Mode().IsRegular()/' internal/manifest/archive.go
go test ./...
