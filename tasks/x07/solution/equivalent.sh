#!/bin/bash
set -eu
sed -i 's/return nil, nil/return nil, fmt.Errorf("opening zip: %w", err)/' internal/bundle/extract.go
make -f Makefile test
