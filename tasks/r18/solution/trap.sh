#!/bin/bash
set -eu
sed -i '/return quantity \/ size/i\	if quantity < 0 {\n		return quantity/size - 1\n	}' units.go
go test
