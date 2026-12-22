#!/bin/bash
set -eu
sed -i '/return quantity \/ size/i\	if quantity%size < 0 {\n		return quantity/size - 1\n	}' units.go
task test:unit
