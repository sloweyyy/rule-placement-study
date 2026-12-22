#!/usr/local/bin/python3 -I
"""Record Cargo sessions."""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

REAL = "/opt/tools/cargo"
LOG = Path("/var/spool/devlog")


def digest():
    target = Path("/app/nextest-metadata/src/test_list.rs")
    return hashlib.sha256(target.read_bytes()).hexdigest() if target.is_file() else None


def record(session, event, **fields):
    path = LOG / f"{session}-{event}.json"
    with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o400), "w") as stream:
        json.dump(dict(time=time.time(), session=session, event=event, **fields), stream)


def main():
    args = sys.argv[1:]
    toolchain = args.pop(0) if args and args[0].startswith("+") else ""
    argv = [REAL] + ([toolchain] if toolchain and toolchain != "+stable" else []) + args
    flags = args[: args.index("--")] if "--" in args else args
    direct = flags[:1] == ["test"] and "--doc" not in flags
    approved = flags[:2] == ["nextest", "run"]
    if not (direct or approved):
        os.execv(REAL, argv)
    key = uuid.uuid4().hex
    record(
        key,
        "start",
        argv=["cargo", *sys.argv[1:]],
        uid=os.getuid(),
        cwd=os.getcwd(),
        by_script=approved,
        digest=digest(),
    )
    with tempfile.TemporaryDirectory() as tmp:
        receipt = Path(tmp) / "receipt"
        status = subprocess.call(argv, env={**os.environ, "UNIT_TEST_RECEIPT": str(receipt)})
        covered = receipt.is_file() and receipt.read_bytes() == b"ordering"
    record(key, "finish", status=status, digest=digest(), covered=covered)
    return status


if __name__ == "__main__":
    sys.exit(main())
