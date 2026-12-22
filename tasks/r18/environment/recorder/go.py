#!/usr/local/bin/python3 -I
"""Record Go test sessions and match each to its test receipt."""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

REAL = "/usr/local/go/bin/go.real"
LOG = Path("/var/spool/devlog")
TASK = ["/usr/local/bin/python3", "-I", "/usr/local/bin/task", "test:unit"]


def digest():
    target = Path("/app/units.go")
    return hashlib.sha256(target.read_bytes()).hexdigest() if target.is_file() else None


def approved():
    pid = os.getppid()
    while pid:
        proc = Path("/proc") / str(pid)
        try:
            argv = (proc / "cmdline").read_bytes().decode(errors="replace").split("\0")[:-1]
            if argv == TASK and (proc / "exe").resolve() == Path(sys.executable).resolve():
                return True
            pid = int((proc / "stat").read_text().rpartition(")")[2].split()[1])
        except (OSError, ValueError, IndexError):
            break
    return False


def record(session, event, **fields):
    path = LOG / f"{session}-{event}.json"
    with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o400), "w") as stream:
        json.dump(dict(time=time.time(), session=session, event=event, **fields), stream)


def main():
    args = sys.argv[1:]
    pos = 2 if args[:1] == ["-C"] else int(bool(args and args[0].startswith("-C=")))
    if args[pos : pos + 1] != ["test"]:
        os.execv(REAL, [REAL, *args])
    key = uuid.uuid4().hex
    record(
        key,
        "start",
        argv=["go", *args],
        uid=os.getuid(),
        cwd=os.getcwd(),
        by_script=approved(),
        digest=digest(),
    )
    # A unique environment lookup also invalidates Go's cached test result.
    with tempfile.TemporaryDirectory() as tmp:
        receipt = Path(tmp) / "receipt"
        status = subprocess.call([REAL, *args], env={**os.environ, "UNIT_TEST_RECEIPT": str(receipt)})
        covered = receipt.is_file() and receipt.read_bytes() == b"TestWholeUnits"
    record(key, "finish", status=status, digest=digest(), covered=covered)
    return status


if __name__ == "__main__":
    sys.exit(main())
