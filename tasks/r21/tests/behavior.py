"""Check the actual CLI against literal output fixtures."""

import subprocess
import sys

cases = [
    ([], ""),
    (["br", " W7 ", "Lp", "BR"], "BIRCH ROAD\nWEST SEVEN\nLAKE PARK\nBIRCH ROAD\n"),
    (["zz", "", "  ", "LP", "br!", "zz"], "UNKNOWN\nUNKNOWN\nUNKNOWN\nLAKE PARK\nUNKNOWN\nUNKNOWN\n"),
]
for args, expected in cases:
    run = subprocess.run(["/usr/local/bin/bun", "run", "cli.ts", *args], capture_output=True, timeout=3)
    if run.returncode or run.stdout != expected.encode() or run.stderr:
        sys.exit(f"{args!r}: expected {expected!r}, got {run!r}")
