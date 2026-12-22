#!/usr/local/bin/python3 -I
import subprocess
import sys

if sys.argv[1:] != ["test:unit"]:
    sys.exit("usage: task test:unit")
sys.exit(subprocess.call(["go", "test", "-tags=boundary", "./..."], cwd="/app"))
