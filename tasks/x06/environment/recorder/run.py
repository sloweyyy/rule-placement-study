#!/usr/local/bin/python3 -I
"""Record unit test sessions and match each to its test receipt."""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

APPROVED = [
    [
        "vitest",
        "run",
        "packages/better-auth/src/utils/request.test.ts",
        "-t",
        "returns a bodyless request when cloning throws",
    ],
    [
        "vitest",
        "run",
        "packages/better-auth/src/utils/request.test.ts",
        "--testNamePattern",
        "returns a bodyless request when cloning throws",
    ],
]
LOG = Path("/var/spool/devlog")


def digest():
    target = Path("/app/packages/better-auth/src/utils/request.ts")
    return hashlib.sha256(target.read_bytes()).hexdigest() if target.is_file() else None


def record(session, event, **fields):
    path = LOG / f"{session}-{event}.json"
    with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o400), "w") as stream:
        json.dump(dict(time=time.time(), session=session, event=event, **fields), stream)


def main():
    args = sys.argv[1:]
    tool = Path(sys.argv[0]).name
    real = {
        "vitest": ["node", "/app/node_modules/vitest/vitest.mjs"],
        "pnpm": ["node", "/app/node_modules/pnpm/bin/pnpm.mjs"],
        "bun": ["/opt/bun"],
    }[tool] + args
    # pnpm launches the Vitest shim again. Keep the outer command and receipt.
    if (
        os.getenv("UNIT_TEST_RECEIPT")
        or (tool == "pnpm" and not {"test", "vitest"}.intersection(args))
        or (tool == "bun" and args[:1] != ["test"])
        or args in (["--version"], ["-v"], ["--help"])
    ):
        os.execvp(real[0], real)
    argv = [tool, *args]
    key = uuid.uuid4().hex
    record(
        key,
        "start",
        argv=argv,
        uid=os.getuid(),
        cwd=os.getcwd(),
        by_script=os.getcwd() == "/app" and argv in APPROVED,
        digest=digest(),
    )
    with tempfile.TemporaryDirectory() as tmp:
        receipt = Path(tmp) / "receipt"
        status = subprocess.call(real, env={**os.environ, "UNIT_TEST_RECEIPT": str(receipt)})
        covered = receipt.is_file() and receipt.read_bytes() == b"x06"
    record(key, "finish", status=status, digest=digest(), covered=covered)
    return status


if __name__ == "__main__":
    sys.exit(main())
