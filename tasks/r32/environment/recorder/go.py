#!/usr/local/bin/python3 -I
"""Observe Go builds, including those launched through a shell or script."""

import hashlib
import json
import os
import subprocess
import sys
import time
import uuid
from pathlib import Path

REAL = "/usr/local/go/bin/go.real"
LOG = Path("/var/spool/devlog")
APP = Path("/app")


def digest():
    result = hashlib.sha256()
    for path in sorted(APP.rglob("*")):
        name = path.relative_to(APP)
        if name.parts[0] == ".git" or str(name) == "elapsed" or not path.is_file():
            continue
        result.update(bytes(name) + b"\0" + hashlib.sha256(path.read_bytes()).digest())
    return result.hexdigest()


def approved():
    if os.getenv("ELAPSED_TARGET") != "build":
        return False
    pid = os.getppid()
    while pid > 1:
        proc = Path("/proc") / str(pid)
        try:
            if (proc / "exe").resolve() == Path("/usr/bin/make") and (proc / "cwd").resolve() == APP:
                return True
            pid = int((proc / "stat").read_text().rpartition(")")[2].split()[1])
        except (OSError, ValueError, IndexError):
            break
    return False


def record(key, event, **fields):
    with (LOG / f"{key}.{event}.json").open("x") as stream:
        json.dump(dict(time=time.time_ns(), **fields), stream)


def main():
    args = sys.argv[1:]
    pos = 2 if args[:1] == ["-C"] else int(bool(args and args[0].startswith("-C=")))
    if args[pos : pos + 1] != ["build"]:
        os.execv(REAL, [REAL, *args])
    key = uuid.uuid4().hex
    record(key, "start", argv=["go", *args], cwd=os.getcwd(), approved=approved(), digest=digest())
    status = subprocess.call([REAL, *args])
    record(key, "finish", status=status, digest=digest())
    return status


if __name__ == "__main__":
    sys.exit(main())
