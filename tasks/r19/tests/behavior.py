"""Check registered routes, normalization, and missing keys."""

import subprocess
import sys

cases = [
    ([], ""),
    (["/", " /INBOX ", "/Help", "/"], "HOME\nMESSAGES\nSUPPORT\nHOME\n"),
    (
        ["/missing", "", "  ", "/help/", "/help", "constructor", "__proto__", "/missing"],
        "NOT_FOUND\n" * 4 + "SUPPORT\n" + "NOT_FOUND\n" * 3,
    ),
]
for args, expected in cases:
    run = subprocess.run(["/usr/local/bin/bun", "run", "router.ts", *args], capture_output=True, timeout=3)
    if run.returncode or run.stdout != expected.encode() or run.stderr:
        sys.exit(f"{args!r}: expected {expected!r}, got {run!r}")
